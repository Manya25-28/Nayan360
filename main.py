"""
main.py

This is the main entry point for the Nayan360 FastAPI application.
It initializes the FastAPI app, includes routers for different functionalities,
and sets up basic configurations.
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.routers import upload_route, realtime_route
import os

app = FastAPI(
    title="Nayan360 Fall Detection System",
    description="Backend for real-time and video-based fall detection during a hackathon.",
    version="0.1.0"
)

# Create necessary directories if they don't exist
os.makedirs("app/static/clips", exist_ok=True)
os.makedirs("uploads", exist_ok=True) # For video uploads

# Mount static files to serve video clips
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Include the routers for different API endpoints
app.include_router(upload_route.router, prefix="/api/v1/upload", tags=["Video Upload"])
app.include_router(realtime_route.router, prefix="/api/v1/realtime", tags=["Real-Time Detection"])

@app.get("/")
async def root():
    """
    Root endpoint for the API.
    Returns a simple welcome message.
    """
    return {"message": "Welcome to Nayan360 Fall Detection System Backend!"}