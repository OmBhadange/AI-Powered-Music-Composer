"""
LSTM-based Music Generation Model
Generates musical sequences (notes and durations) based on learned patterns
"""

import torch
import torch.nn as nn
import numpy as np
from typing import List, Tuple


class MusicLSTM(nn.Module):
    """
    LSTM Neural Network for Music Generation
    
    Architecture:
    - Embedding layers for notes and durations
    - Multi-layer LSTM
    - Fully connected output layers
    """
    
    def __init__(
        self,
        num_notes: int = 128,
        num_durations: int = 32,
        embedding_dim: int = 128,
        hidden_size: int = 256,
        num_layers: int = 2,
        dropout: float = 0.3
    ):
        super(MusicLSTM, self).__init__()
        
        self.num_notes = num_notes
        self.num_durations = num_durations
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        # Embedding layers
        self.note_embedding = nn.Embedding(num_notes, embedding_dim)
        self.duration_embedding = nn.Embedding(num_durations, embedding_dim)
        
        # LSTM layer
        self.lstm = nn.LSTM(
            input_size=embedding_dim * 2,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0
        )
        
        # Output layers
        self.fc_note = nn.Linear(hidden_size, num_notes)
        self.fc_duration = nn.Linear(hidden_size, num_durations)
        
    def forward(
        self,
        notes: torch.Tensor,
        durations: torch.Tensor,
        hidden: Tuple[torch.Tensor, torch.Tensor] = None
    ) -> Tuple[torch.Tensor, torch.Tensor, Tuple[torch.Tensor, torch.Tensor]]:
        """
        Forward pass through the network
        
        Args:
            notes: Tensor of note indices [batch_size, seq_len]
            durations: Tensor of duration indices [batch_size, seq_len]
            hidden: Optional hidden state tuple (h, c)
            
        Returns:
            note_logits: Predictions for next notes
            duration_logits: Predictions for next durations
            hidden: Updated hidden state
        """
        # Embed inputs
        note_embed = self.note_embedding(notes)
        duration_embed = self.duration_embedding(durations)
        
        # Concatenate embeddings
        x = torch.cat([note_embed, duration_embed], dim=-1)
        
        # LSTM forward pass
        if hidden is None:
            lstm_out, hidden = self.lstm(x)
        else:
            lstm_out, hidden = self.lstm(x, hidden)
        
        # Generate predictions
        note_logits = self.fc_note(lstm_out)
        duration_logits = self.fc_duration(lstm_out)
        
        return note_logits, duration_logits, hidden
    
    def generate(
        self,
        seed_notes: List[int],
        seed_durations: List[int],
        length: int = 100,
        temperature: float = 1.0,
        device: str = 'cpu'
    ) -> Tuple[List[int], List[int]]:
        """
        Generate a music sequence
        
        Args:
            seed_notes: Initial note sequence
            seed_durations: Initial duration sequence
            length: Total length to generate
            temperature: Sampling temperature (higher = more random)
            device: Device to run on
            
        Returns:
            generated_notes: List of generated note indices
            generated_durations: List of generated duration indices
        """
        self.eval()
        
        with torch.no_grad():
            # Initialize with seed
            notes = torch.tensor([seed_notes], dtype=torch.long, device=device)
            durations = torch.tensor([seed_durations], dtype=torch.long, device=device)
            
            generated_notes = list(seed_notes)
            generated_durations = list(seed_durations)
            
            hidden = None
            
            # Generate remaining sequence
            for _ in range(length - len(seed_notes)):
                # Forward pass
                note_logits, duration_logits, hidden = self.forward(notes, durations, hidden)
                
                # Get last predictions
                note_logits = note_logits[:, -1, :] / temperature
                duration_logits = duration_logits[:, -1, :] / temperature
                
                # Sample from distributions
                note_probs = torch.softmax(note_logits, dim=-1)
                duration_probs = torch.softmax(duration_logits, dim=-1)
                
                next_note = torch.multinomial(note_probs, 1).item()
                next_duration = torch.multinomial(duration_probs, 1).item()
                
                # Append to sequences
                generated_notes.append(next_note)
                generated_durations.append(next_duration)
                
                # Update input for next iteration
                notes = torch.tensor([[next_note]], dtype=torch.long, device=device)
                durations = torch.tensor([[next_duration]], dtype=torch.long, device=device)
        
        return generated_notes, generated_durations


def get_mood_scale(mood: str) -> List[int]:
    """
    Get appropriate musical scale for a given mood
    
    Args:
        mood: Mood string (happy, sad, energetic, calm, etc.)
        
    Returns:
        List of MIDI note numbers forming the scale
    """
    scales = {
        'happy': [60, 62, 64, 65, 67, 69, 71, 72],  # C Major
        'sad': [60, 62, 63, 65, 67, 68, 70, 72],    # C Minor
        'energetic': [60, 62, 64, 67, 69, 72],       # C Major Pentatonic
        'calm': [60, 62, 64, 67, 69],                # Pentatonic
        'mysterious': [60, 61, 63, 66, 67, 70],      # Diminished
        'romantic': [60, 62, 64, 65, 67, 69, 71],    # Major
        'dark': [60, 62, 63, 65, 67, 68, 70],        # Natural Minor
        'uplifting': [60, 62, 64, 65, 67, 69, 71, 72] # Major
    }
    
    return scales.get(mood.lower(), scales['calm'])


def get_tempo_for_mood(mood: str) -> int:
    """
    Get appropriate tempo (BPM) for a given mood
    
    Args:
        mood: Mood string
        
    Returns:
        Tempo in BPM
    """
    tempos = {
        'happy': 130,
        'sad': 70,
        'energetic': 160,
        'calm': 80,
        'mysterious': 95,
        'romantic': 85,
        'dark': 75,
        'uplifting': 140
    }
    
    return tempos.get(mood.lower(), 100)
