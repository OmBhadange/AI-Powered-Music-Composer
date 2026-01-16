"""
MIDI Synthesis Module
Converts note sequences to MIDI files
"""

import pretty_midi
import numpy as np
from typing import List, Tuple
import os


class MIDISynthesizer:
    """
    Synthesizes MIDI files from note and duration sequences
    """
    
    def __init__(self, sample_rate: int = 22050):
        self.sample_rate = sample_rate
        
        # Duration mapping (index to seconds)
        self.duration_map = {
            0: 0.125,   # 32nd note
            1: 0.1875,  # Dotted 32nd
            2: 0.25,    # 16th note
            3: 0.375,   # Dotted 16th
            4: 0.5,     # 8th note
            5: 0.75,    # Dotted 8th
            6: 1.0,     # Quarter note
            7: 1.5,     # Dotted quarter
            8: 2.0,     # Half note
            9: 3.0,     # Dotted half
            10: 4.0,    # Whole note
        }
        
        # Genre to instrument mapping (MIDI program numbers)
        self.genre_instruments = {
            'classical': [0, 40, 42, 73],  # Piano, Violin, Cello, Flute
            'electronic': [80, 81, 82, 88],  # Synth Lead, Synth Pad
            'jazz': [0, 25, 32, 64],  # Piano, Guitar, Bass, Saxophone
            'ambient': [88, 89, 90, 91],  # Pads
            'rock': [24, 25, 33, 34],  # Guitar, Bass
            'cinematic': [48, 49, 50, 51],  # Strings
            'pop': [0, 24, 33, 80],  # Piano, Guitar, Bass, Synth
            'folk': [24, 25, 40, 73]  # Acoustic instruments
        }
    
    def notes_to_midi(
        self,
        notes: List[int],
        durations: List[int],
        tempo: int = 120,
        instrument: int = 0,
        output_path: str = None
    ) -> pretty_midi.PrettyMIDI:
        """
        Convert note and duration sequences to MIDI
        
        Args:
            notes: List of MIDI note numbers
            durations: List of duration indices
            tempo: Tempo in BPM
            instrument: MIDI instrument program number
            output_path: Optional path to save MIDI file
            
        Returns:
            PrettyMIDI object
        """
        # Create MIDI object
        midi = pretty_midi.PrettyMIDI(initial_tempo=tempo)
        
        # Create instrument
        midi_instrument = pretty_midi.Instrument(program=instrument)
        
        # Add notes
        current_time = 0.0
        for note, duration in zip(notes, durations):
            # Get duration in seconds
            duration_idx = min(duration, 10)
            note_duration = self.duration_map.get(duration_idx, 0.5)
            
            # Adjust for tempo
            note_duration = note_duration * (120.0 / tempo)
            
            # Create note (only if valid MIDI range)
            if 0 <= note < 128:
                midi_note = pretty_midi.Note(
                    velocity=80,
                    pitch=int(note),
                    start=current_time,
                    end=current_time + note_duration
                )
                midi_instrument.notes.append(midi_note)
            
            current_time += note_duration
        
        # Add instrument to MIDI
        midi.instruments.append(midi_instrument)
        
        # Save if path provided
        if output_path:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            midi.write(output_path)
        
        return midi
    
    def create_multi_track(
        self,
        notes: List[int],
        durations: List[int],
        genre: str = 'classical',
        tempo: int = 120,
        output_path: str = None
    ) -> pretty_midi.PrettyMIDI:
        """
        Create multi-track MIDI with melody and harmony
        
        Args:
            notes: Melody note sequence
            durations: Duration sequence
            genre: Music genre (determines instruments)
            tempo: Tempo in BPM
            output_path: Path to save MIDI file
            
        Returns:
            PrettyMIDI object
        """
        # Create MIDI object
        midi = pretty_midi.PrettyMIDI(initial_tempo=tempo)
        
        # Get instruments for genre
        instruments = self.genre_instruments.get(genre.lower(), [0, 48])
        
        # Add melody track
        melody_instrument = pretty_midi.Instrument(program=instruments[0])
        self._add_notes_to_instrument(
            melody_instrument, notes, durations, tempo, velocity=90
        )
        midi.instruments.append(melody_instrument)
        
        # Add harmony track if multiple instruments available
        if len(instruments) > 1:
            harmony_notes = self._generate_harmony(notes)
            harmony_instrument = pretty_midi.Instrument(program=instruments[1])
            self._add_notes_to_instrument(
                harmony_instrument, harmony_notes, durations, tempo, velocity=70
            )
            midi.instruments.append(harmony_instrument)
        
        # Save if path provided
        if output_path:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            midi.write(output_path)
        
        return midi
    
    def _add_notes_to_instrument(
        self,
        instrument: pretty_midi.Instrument,
        notes: List[int],
        durations: List[int],
        tempo: int,
        velocity: int = 80
    ):
        """Helper to add notes to a MIDI instrument"""
        current_time = 0.0
        
        for note, duration in zip(notes, durations):
            duration_idx = min(duration, 10)
            note_duration = self.duration_map.get(duration_idx, 0.5) * (120.0 / tempo)
            
            if 0 <= note < 128:
                midi_note = pretty_midi.Note(
                    velocity=velocity,
                    pitch=int(note),
                    start=current_time,
                    end=current_time + note_duration
                )
                instrument.notes.append(midi_note)
            
            current_time += note_duration
    
    def _generate_harmony(self, notes: List[int], interval: int = 4) -> List[int]:
        """
        Generate harmony notes (thirds above melody)
        
        Args:
            notes: Melody notes
            interval: Interval in semitones (4 = major third)
            
        Returns:
            Harmony note sequence
        """
        harmony = []
        for note in notes:
            harmony_note = min(note + interval, 127)
            harmony.append(harmony_note)
        return harmony


def get_genre_instrument(genre: str) -> int:
    """
    Get primary instrument for a genre
    
    Args:
        genre: Genre name
        
    Returns:
        MIDI program number
    """
    instruments = {
        'classical': 0,  # Acoustic Grand Piano
        'electronic': 80,  # Synth Lead
        'jazz': 0,  # Piano
        'ambient': 88,  # Pad
        'rock': 24,  # Acoustic Guitar
        'cinematic': 48,  # String Ensemble
        'pop': 0,  # Piano
        'folk': 24  # Acoustic Guitar
    }
    
    return instruments.get(genre.lower(), 0)
