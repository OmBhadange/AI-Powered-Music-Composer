"""
Data Preprocessing for Music Training
Processes MIDI files into training sequences
"""

import os
import numpy as np
from music21 import converter, instrument, note, chord, stream
from typing import List, Tuple
import pickle


def extract_notes_from_midi(midi_file: str) -> List[Tuple[int, float]]:
    """
    Extract notes and durations from MIDI file
    
    Args:
        midi_file: Path to MIDI file
        
    Returns:
        List of (note, duration) tuples
    """
    try:
        midi = converter.parse(midi_file)
        notes_to_parse = None
        
        # Get all notes from the MIDI file
        try:
            parts = instrument.partitionByInstrument(midi)
            if parts:
                notes_to_parse = parts.parts[0].recurse()
            else:
                notes_to_parse = midi.flat.notes
        except:
            notes_to_parse = midi.flat.notes
        
        notes_durations = []
        
        for element in notes_to_parse:
            if isinstance(element, note.Note):
                # Single note
                notes_durations.append((element.pitch.midi, element.duration.quarterLength))
            elif isinstance(element, chord.Chord):
                # Chord - take the highest note
                notes_durations.append((element.pitches[-1].midi, element.duration.quarterLength))
        
        return notes_durations
    
    except Exception as e:
        print(f"Error processing {midi_file}: {e}")
        return []


def duration_to_index(duration: float) -> int:
    """
    Convert duration in quarter notes to index
    
    Args:
        duration: Duration in quarter notes
        
    Returns:
        Duration index (0-31)
    """
    # Map common durations to indices
    duration_map = {
        0.125: 0,   # 32nd
        0.1875: 1,  # Dotted 32nd
        0.25: 2,    # 16th
        0.375: 3,   # Dotted 16th
        0.5: 4,     # 8th
        0.75: 5,    # Dotted 8th
        1.0: 6,     # Quarter
        1.5: 7,     # Dotted quarter
        2.0: 8,     # Half
        3.0: 9,     # Dotted half
        4.0: 10,    # Whole
    }
    
    # Find closest duration
    closest = min(duration_map.keys(), key=lambda x: abs(x - duration))
    return duration_map[closest]


def process_midi_directory(input_dir: str, output_file: str):
    """
    Process all MIDI files in directory
    
    Args:
        input_dir: Directory containing MIDI files
        output_file: Path to save processed data
    """
    all_notes = []
    all_durations = []
    
    # Process all MIDI files
    midi_files = [f for f in os.listdir(input_dir) if f.endswith(('.mid', '.midi'))]
    
    print(f"Processing {len(midi_files)} MIDI files...")
    
    for midi_file in midi_files:
        file_path = os.path.join(input_dir, midi_file)
        notes_durations = extract_notes_from_midi(file_path)
        
        if notes_durations:
            notes = [nd[0] for nd in notes_durations]
            durations = [duration_to_index(nd[1]) for nd in notes_durations]
            
            all_notes.extend(notes)
            all_durations.extend(durations)
    
    # Save processed data
    data = {
        'notes': all_notes,
        'durations': all_durations,
        'num_samples': len(all_notes)
    }
    
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, 'wb') as f:
        pickle.dump(data, f)
    
    print(f"Processed {len(all_notes)} notes")
    print(f"Data saved to {output_file}")
    
    return data


def create_sequences(notes: List[int], durations: List[int], seq_length: int = 100):
    """
    Create training sequences from notes and durations
    
    Args:
        notes: List of note values
        durations: List of duration values
        seq_length: Length of each sequence
        
    Returns:
        Input and target sequences
    """
    note_sequences = []
    duration_sequences = []
    note_targets = []
    duration_targets = []
    
    # Create sequences
    for i in range(len(notes) - seq_length):
        note_seq = notes[i:i + seq_length]
        duration_seq = durations[i:i + seq_length]
        note_target = notes[i + seq_length]
        duration_target = durations[i + seq_length]
        
        note_sequences.append(note_seq)
        duration_sequences.append(duration_seq)
        note_targets.append(note_target)
        duration_targets.append(duration_target)
    
    return (
        np.array(note_sequences),
        np.array(duration_sequences),
        np.array(note_targets),
        np.array(duration_targets)
    )


if __name__ == "__main__":
    # Example usage
    input_dir = "../dataset/raw_midi"
    output_file = "../dataset/processed/music_data.pkl"
    
    if os.path.exists(input_dir) and os.listdir(input_dir):
        data = process_midi_directory(input_dir, output_file)
        print(f"Preprocessing complete!")
    else:
        print(f"No MIDI files found in {input_dir}")
        print("Please add MIDI files to the raw_midi directory first")
