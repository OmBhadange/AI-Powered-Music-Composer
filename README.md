# AI-Powered Music Composer

A full-stack AI application that generates original music compositions using LSTM neural networks. Select mood, genre, and parameters to create unique MIDI files.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![PyTorch](https://img.shields.io/badge/PyTorch-2.1.0-red.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)

## 🎵 Features

- **LSTM Neural Network** - Deep learning model with 256 hidden units for music generation
- **Mood-Based Generation** - 8 moods with appropriate musical scales and tempos
- **Genre-Specific Instrumentation** - 8 genres with authentic MIDI instruments
- **Multi-Track MIDI** - Automatic melody and harmony generation
- **Customizable Parameters** - Control tempo, duration, and creativity
- **Beautiful Web Interface** - Modern UI with glassmorphism and animations
- **REST API** - Easy integration with other applications

## 🚀 Tech Stack

### Backend
- **Python 3.8+**
- **FastAPI** - Modern REST API framework
- **PyTorch** - Deep learning framework
- **Music21** - Music analysis and generation
- **Pretty-MIDI** - MIDI file creation

### Frontend
- **HTML5, CSS3, JavaScript**
- **Vanilla CSS** - No framework dependencies
- **Responsive Design** - Works on all devices

### AI/ML
- **LSTM Architecture** - 2-layer LSTM with 256 hidden units
- **Embedding Layers** - 128-dimensional embeddings for notes and durations
- **Temperature Sampling** - Adjustable creativity parameter

## 📁 Project Structure

```
AI-Powered-Music-Composer/
├── backend/
│   ├── app.py                    # FastAPI application
│   ├── api/
│   │   └── routes.py             # API endpoints
│   ├── model/
│   │   ├── music_lstm.py         # LSTM model architecture
│   │   └── midi_synthesizer.py   # MIDI synthesis
│   └── requirements.txt          # Python dependencies
├── frontend/
│   ├── index.html                # Main HTML file
│   ├── styles.css                # Styling
│   └── script.js                 # Frontend logic
├── training/
│   ├── preprocess.py             # Data preprocessing
│   └── train_model.py            # Model training script
├── dataset/
│   ├── raw_midi/                 # Raw MIDI files
│   └── processed/                # Processed data
├── outputs/
│   └── generated_music/          # Generated MIDI files
└── README.md
```

## 🛠️ Setup Instructions

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Start the server:**
   ```bash
   python app.py
   ```

   The API will be available at `http://localhost:8000`

### Frontend Setup

1. **Open frontend:**
   Simply open `frontend/index.html` in your web browser, or use a local server:
   ```bash
   cd frontend
   python -m http.server 3000
   ```

   Access at `http://localhost:3000`

## 🎓 How to Train the Model

### 1. Prepare Dataset

Add MIDI files to `dataset/raw_midi/` directory. You can use:
- Public domain MIDI files
- Your own compositions
- Classical music MIDI files

### 2. Preprocess Data

```bash
cd training
python preprocess.py
```

This will:
- Extract notes and durations from MIDI files
- Convert to numerical sequences
- Save processed data to `dataset/processed/`

### 3. Train Model

```bash
python train_model.py
```

Training parameters:
- **Epochs:** 50 (adjustable)
- **Batch Size:** 32
- **Learning Rate:** 0.001
- **Sequence Length:** 100

The trained model will be saved to `backend/model/trained_model.pth`

## 🎹 How to Use

### Web Interface

1. **Start the backend server** (see Backend Setup)
2. **Open the frontend** in your browser
3. **Select mood** (happy, sad, energetic, calm, etc.)
4. **Choose genre** (classical, electronic, jazz, etc.)
5. **Set parameters:**
   - Tempo (40-200 BPM)
   - Duration (10-500 notes)
   - Creativity (0.5-2.0)
6. **Click "Generate Music"**
7. **Download** the generated MIDI file

### API Usage

#### Generate Music

```bash
curl -X POST http://localhost:8000/api/generate-music \
  -H "Content-Type: application/json" \
  -d '{
    "mood": "happy",
    "genre": "electronic",
    "tempo": 130,
    "duration": 100,
    "temperature": 1.0
  }'
```

#### Get Available Moods

```bash
curl http://localhost:8000/api/moods
```

#### Get Available Genres

```bash
curl http://localhost:8000/api/genres
```

## 🎨 Available Options

### Moods (8)
- **Happy** - Upbeat, positive (120-140 BPM)
- **Sad** - Melancholic, slow (60-80 BPM)
- **Energetic** - Fast, dynamic (140-180 BPM)
- **Calm** - Peaceful, relaxed (60-90 BPM)
- **Mysterious** - Enigmatic (80-110 BPM)
- **Romantic** - Emotional, tender (70-100 BPM)
- **Dark** - Somber, intense (70-90 BPM)
- **Uplifting** - Inspiring, bright (130-150 BPM)

### Genres (8)
- **Classical** - Piano, Violin, Cello, Flute
- **Electronic** - Synth Lead, Synth Pad
- **Jazz** - Piano, Guitar, Bass, Saxophone
- **Ambient** - Atmospheric Pads
- **Rock** - Electric Guitar, Bass
- **Cinematic** - Orchestral Strings
- **Pop** - Piano, Guitar, Synth
- **Folk** - Acoustic instruments

## 🔧 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API information |
| `/health` | GET | Health check |
| `/api/generate-music` | POST | Generate music |
| `/api/moods` | GET | List available moods |
| `/api/genres` | GET | List available genres |
| `/api/info` | GET | System information |
| `/api/download/{filename}` | GET | Download MIDI file |

## 🧠 Model Architecture

```
Input (Notes + Durations)
    ↓
Embedding Layers (128-dim)
    ↓
LSTM (256 hidden units, 2 layers)
    ↓
Fully Connected Layers
    ↓
Output (Next Note + Duration)
```

### Model Parameters
- **Hidden Size:** 256
- **Num Layers:** 2
- **Embedding Dim:** 128
- **Dropout:** 0.3
- **Note Range:** 128 (full MIDI range)
- **Duration Types:** 32

## 🌟 How It Works

1. **User Input** - Select mood, genre, and parameters
2. **Seed Generation** - Create initial sequence based on mood's musical scale
3. **LSTM Generation** - Model generates note and duration sequences
4. **MIDI Synthesis** - Convert sequences to multi-track MIDI
5. **Download** - User receives generated MIDI file

## 📊 Example Output

```json
{
  "success": true,
  "message": "Music generated successfully",
  "filename": "happy_electronic_20260116_223045.mid",
  "download_url": "/api/download/happy_electronic_20260116_223045.mid",
  "metadata": {
    "mood": "happy",
    "genre": "electronic",
    "tempo": 130,
    "num_notes": 100,
    "duration_seconds": 45.2,
    "temperature": 1.0
  }
}
```

## 🚧 Future Enhancements

- [ ] WAV file export
- [ ] In-browser MIDI playback
- [ ] User accounts and saved compositions
- [ ] More sophisticated models (Transformer, VAE)
- [ ] Real-time audio visualization
- [ ] Collaborative features

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 👨‍💻 Author

Created as a demonstration of AI-powered music generation using deep learning.

## 🙏 Acknowledgments

- PyTorch team for the deep learning framework
- FastAPI for the excellent API framework
- Music21 for music analysis capabilities
- Pretty-MIDI for MIDI file generation

---

**Built with ❤️ using PyTorch, FastAPI, and LSTM Neural Networks**
