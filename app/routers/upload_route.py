"""
upload_route.py

This module defines the FastAPI route for handling video uploads for fall detection.
It processes uploaded videos, simulates fall detection, extracts clips, and sends alerts.
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from app.services import detection_service, alert_service, clip_service
from app.utils import file_utils, video_utils
from app.data import logs
import os
import uuid
from datetime import datetime

router = APIRouter()

@router.post("/")
async def upload_video_for_detection(
    background_tasks: BackgroundTasks,
    video_file: UploadFile = File(..., description="Video file (.mp4 or .avi) for fall detection.")
):
    """
    Handles the upload of a video file for fall detection.

    Args:
        background_tasks (BackgroundTasks): FastAPI's background task manager.
        video_file (UploadFile): The uploaded video file.

    Returns:
        dict: A message indicating the status of the video processing.

    Raises:
        HTTPException: If the file type is not supported.
    """
    if not video_file.filename.lower().endswith(('.mp4', '.avi')):
        raise HTTPException(status_code=400, detail="Invalid file type. Only .mp4 and .avi are supported.")

    # Save the uploaded file
    file_extension = os.path.splitext(video_file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    upload_path = f"uploads/{unique_filename}"
    await file_utils.save_upload_file(video_file, upload_path)
    print(f"Video saved to: {upload_path}")

    # Run detection and alert sending in the background
    background_tasks.add_task(
        _process_uploaded_video,
        upload_path
    )

    return {"message": "Video uploaded successfully. Processing in background.", "filename": unique_filename}

async def _process_uploaded_video(video_path: str):
    """
    Internal function to process the uploaded video, simulate detection,
    extract clips, and send alerts. Designed to be run as a background task.

    Args:
        video_path (str): The path to the uploaded video file.
    """
    try:
        print(f"Starting simulated detection for video: {video_path}")
        # Simulate fall detection in the video
        # In a real scenario, detection_service.detect_video would return actual detection info
        fall_detected_frame = await detection_service.detect_video(video_path)

        if fall_detected_frame:
            print(f"Simulated: Fall detected in {video_path} at frame {fall_detected_frame}!")
            # Extract 10-sec clip around the simulated fall
            clip_filename = f"clip_{uuid.uuid4()}.mp4"
            clip_path = f"app/static/clips/{clip_filename}"
            print(f"Extracting clip to: {clip_path}")
            
            # Use video_utils for frame-based clip extraction
            video_utils.extract_clip_from_video(video_path, clip_path, fall_detected_frame, duration_seconds=10)
            
            print("Clip extraction complete.")

            # Send alert
            alert_message = f"🚨 Fall detected in uploaded video! View clip: http://localhost:8000/static/clips/{clip_filename}"
            alert_status = await alert_service.send_alert(alert_message, clip_path)

            # Log the detection
            logs.add_log_entry({
                "timestamp": datetime.now().isoformat(),
                "mode": "upload",
                "clip_path": f"/static/clips/{clip_filename}",
                "alert_sent": alert_status
            })
            print(f"Detection logged. Alert status: {alert_status}")
        else:
            print(f"Simulated: No fall detected in {video_path}.")
            # Log no fall detection if needed, or just delete the file
            # In a real system, you might delete the processed video
            # os.remove(video_path)
            # print(f"Processed video {video_path} deleted.")

    except Exception as e:
        print(f"Error processing video {video_path}: {e}")
    finally:
        # Clean up the uploaded video file after processing (optional)
        # os.remove(video_path)
        pass # Keep for hackathon demo