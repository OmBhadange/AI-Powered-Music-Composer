"""
Music Generation API Endpoints
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
import torch
import os
import random
from datetime import datetime

from ..model.music_lstm import MusicLSTM, get_mood_scale, get_tempo_for_mood
from ..model.midi_synthesizer import MIDISynthesizer, get_genre_instrument


router = APIRouter()

# Initialize model and synthesizer
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model = MusicLSTM().to(device)
synthesizer = MIDISynthesizer()

# Output directory
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'outputs', 'generated_music')
os.makedirs(OUTPUT_DIR, exist_ok=True)


class MusicRequest(BaseModel):
    """Request model for music generation"""
    mood: str = Field(..., description="Mood of the music (happy, sad, energetic, calm, etc.)")
    genre: str = Field(..., description="Genre of the music (classical, electronic, jazz, etc.)")
    tempo: Optional[int] = Field(None, description="Tempo in BPM (optional, auto-selected based on mood)")
    duration: Optional[int] = Field(100, description="Number of notes to generate")
    temperature: Optional[float] = Field(1.0, description="Creativity parameter (0.5-2.0)")


class MusicResponse(BaseModel):
    """Response model for music generation"""
    success: bool
    message: str
    filename: str
    download_url: str
    metadata: dict


@router.post("/generate-music", response_model=MusicResponse)
async def generate_music(request: MusicRequest):
    """
    Generate music based on mood, genre, and parameters
    
    Args:
        request: MusicRequest with mood, genre, tempo, duration, temperature
        
    Returns:
        MusicResponse with file information and download URL
    """
    try:
        # Validate inputs
        if request.duration < 10 or request.duration > 500:
            raise HTTPException(status_code=400, detail="Duration must be between 10 and 500 notes")
        
        if request.temperature < 0.5 or request.temperature > 2.0:
            raise HTTPException(status_code=400, detail="Temperature must be between 0.5 and 2.0")
        
        # Get tempo (use provided or auto-select based on mood)
        tempo = request.tempo if request.tempo else get_tempo_for_mood(request.mood)
        
        # Validate tempo
        if tempo < 40 or tempo > 200:
            raise HTTPException(status_code=400, detail="Tempo must be between 40 and 200 BPM")
        
        # Get mood scale for seed generation
        scale = get_mood_scale(request.mood)
        
        # Generate seed sequence
        seed_length = 8
        seed_notes = [random.choice(scale) for _ in range(seed_length)]
        seed_durations = [6] * seed_length  # Quarter notes
        
        # Generate music sequence using LSTM
        notes, durations = model.generate(
            seed_notes=seed_notes,
            seed_durations=seed_durations,
            length=request.duration,
            temperature=request.temperature,
            device=str(device)
        )
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{request.mood}_{request.genre}_{timestamp}.mid"
        output_path = os.path.join(OUTPUT_DIR, filename)
        
        # Create MIDI file
        midi = synthesizer.create_multi_track(
            notes=notes,
            durations=durations,
            genre=request.genre,
            tempo=tempo,
            output_path=output_path
        )
        
        # Prepare response
        response = MusicResponse(
            success=True,
            message="Music generated successfully",
            filename=filename,
            download_url=f"/api/download/{filename}",
            metadata={
                "mood": request.mood,
                "genre": request.genre,
                "tempo": tempo,
                "num_notes": len(notes),
                "duration_seconds": round(midi.get_end_time(), 2),
                "temperature": request.temperature
            }
        )
        
        return response
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating music: {str(e)}")


@router.get("/moods")
async def get_moods():
    """Get available moods"""
    return {
        "moods": [
            "happy", "sad", "energetic", "calm",
            "mysterious", "romantic", "dark", "uplifting"
        ]
    }


@router.get("/genres")
async def get_genres():
    """Get available genres"""
    return {
        "genres": [
            "classical", "electronic", "jazz", "ambient",
            "rock", "cinematic", "pop", "folk"
        ]
    }


@router.get("/info")
async def get_info():
    """Get API information"""
    return {
        "name": "AI Music Composer API",
        "version": "1.0.0",
        "description": "Generate original music using LSTM neural networks",
        "model": "LSTM with 256 hidden units, 2 layers",
        "features": [
            "Mood-based music generation",
            "Genre-specific instrumentation",
            "Multi-track MIDI synthesis",
            "Customizable tempo and duration"
        ]
    }
