"""
Model Training Script
Trains the LSTM model on processed MIDI data
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import numpy as np
import pickle
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.model.music_lstm import MusicLSTM
from preprocess import create_sequences


class MusicDataset(Dataset):
    """PyTorch Dataset for music sequences"""
    
    def __init__(self, note_seqs, duration_seqs, note_targets, duration_targets):
        self.note_seqs = torch.LongTensor(note_seqs)
        self.duration_seqs = torch.LongTensor(duration_seqs)
        self.note_targets = torch.LongTensor(note_targets)
        self.duration_targets = torch.LongTensor(duration_targets)
    
    def __len__(self):
        return len(self.note_seqs)
    
    def __getitem__(self, idx):
        return (
            self.note_seqs[idx],
            self.duration_seqs[idx],
            self.note_targets[idx],
            self.duration_targets[idx]
        )


def train_model(
    data_file: str,
    model_save_path: str,
    epochs: int = 50,
    batch_size: int = 32,
    learning_rate: float = 0.001,
    seq_length: int = 100
):
    """
    Train the LSTM model
    
    Args:
        data_file: Path to processed data pickle file
        model_save_path: Path to save trained model
        epochs: Number of training epochs
        batch_size: Batch size for training
        learning_rate: Learning rate
        seq_length: Sequence length for training
    """
    # Load processed data
    print("Loading data...")
    with open(data_file, 'rb') as f:
        data = pickle.load(f)
    
    notes = data['notes']
    durations = data['durations']
    
    print(f"Total notes: {len(notes)}")
    
    # Create sequences
    print("Creating sequences...")
    note_seqs, duration_seqs, note_targets, duration_targets = create_sequences(
        notes, durations, seq_length
    )
    
    print(f"Created {len(note_seqs)} sequences")
    
    # Create dataset and dataloader
    dataset = MusicDataset(note_seqs, duration_seqs, note_targets, duration_targets)
    dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
    
    # Initialize model
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Using device: {device}")
    
    model = MusicLSTM().to(device)
    
    # Loss and optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)
    
    # Training loop
    print(f"\nTraining for {epochs} epochs...")
    
    for epoch in range(epochs):
        model.train()
        total_loss = 0
        
        for batch_idx, (note_seq, duration_seq, note_target, duration_target) in enumerate(dataloader):
            # Move to device
            note_seq = note_seq.to(device)
            duration_seq = duration_seq.to(device)
            note_target = note_target.to(device)
            duration_target = duration_target.to(device)
            
            # Forward pass
            note_logits, duration_logits, _ = model(note_seq, duration_seq)
            
            # Get last timestep predictions
            note_logits = note_logits[:, -1, :]
            duration_logits = duration_logits[:, -1, :]
            
            # Calculate loss
            note_loss = criterion(note_logits, note_target)
            duration_loss = criterion(duration_logits, duration_target)
            loss = note_loss + duration_loss
            
            # Backward pass
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
        
        avg_loss = total_loss / len(dataloader)
        print(f"Epoch [{epoch+1}/{epochs}], Loss: {avg_loss:.4f}")
    
    # Save model
    os.makedirs(os.path.dirname(model_save_path), exist_ok=True)
    torch.save(model.state_dict(), model_save_path)
    print(f"\nModel saved to {model_save_path}")


if __name__ == "__main__":
    # Configuration
    data_file = "../dataset/processed/music_data.pkl"
    model_save_path = "../backend/model/trained_model.pth"
    
    # Check if data exists
    if not os.path.exists(data_file):
        print(f"Error: Data file not found at {data_file}")
        print("Please run preprocess.py first to process MIDI files")
        sys.exit(1)
    
    # Train model
    train_model(
        data_file=data_file,
        model_save_path=model_save_path,
        epochs=50,
        batch_size=32,
        learning_rate=0.001,
        seq_length=100
    )
    
    print("\nTraining complete!")
