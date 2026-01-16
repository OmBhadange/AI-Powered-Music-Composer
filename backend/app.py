"""
FastAPI Application - AI Music Composer Backend
Main entry point for the API server
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import os
import uvicorn

from api.routes import router as api_router


# Initialize FastAPI app
app = FastAPI(
    title="AI Music Composer API",
    description="Generate original music using LSTM neural networks",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api", tags=["Music Generation"])

# Output directory for generated music
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'outputs', 'generated_music')
os.makedirs(OUTPUT_DIR, exist_ok=True)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "AI Music Composer API",
        "version": "1.0.0",
        "endpoints": {
            "generate": "/api/generate-music",
            "moods": "/api/moods",
            "genres": "/api/genres",
            "info": "/api/info",
            "download": "/api/download/{filename}"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "API is running"}


@app.get("/api/download/{filename}")
async def download_file(filename: str):
    """
    Download generated MIDI file
    
    Args:
        filename: Name of the MIDI file to download
        
    Returns:
        FileResponse with MIDI file
    """
    file_path = os.path.join(OUTPUT_DIR, filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=file_path,
        media_type="audio/midi",
        filename=filename
    )


if __name__ == "__main__":
    # Run the server
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
