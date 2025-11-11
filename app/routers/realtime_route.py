"""
realtime_route.py

This module defines the FastAPI route for initiating real-time fall detection
using a webcam feed. It simulates detection, buffers frames, extracts clips, and sends alerts.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.services import detection_service, alert_service, clip_service
from app.utils import video_utils
from app.data import logs
import cv2
import time
import random
import uuid
from datetime import datetime
import asyncio

router = APIRouter()

# Global state to simulate real-time processing
# In a production app, this would be managed more robustly (e.g., using WebSockets for streaming)
_is_detecting_live = False
_frame_buffer = [] # To store frames for clip extraction
MAX_BUFFER_SIZE = 300 # Roughly 10 seconds at 30 FPS

@router.get("/detect-live")
async def start_realtime_detection(background_tasks: BackgroundTasks):
    """
    Starts simulated real-time fall detection using a webcam feed.
    This endpoint initiates a background task that continuously reads frames,
    simulates detection, and triggers alerts.

    Args:
        background_tasks (BackgroundTasks): FastAPI's background task manager.

    Returns:
        dict: A message indicating the status of the real-time detection initiation.

    Raises:
        HTTPException: If real-time detection is already running.
    """
    global _is_detecting_live
    if _is_detecting_live:
        raise HTTPException(status_code=400, detail="Real-time detection is already running.")

    _is_detecting_live = True
    print("Initiating real-time detection...")
    background_tasks.add_task(_run_live_detection)
    return {"message": "Real-time detection initiated in background. Check server logs."}

@router.get("/stop-detect-live")
async def stop_realtime_detection():
    """
    Stops the ongoing real-time fall detection process.

    Returns:
        dict: A message indicating the status of the real-time detection stoppage.
    """
    global _is_detecting_live
    if not _is_detecting_live:
        raise HTTPException(status_code=400, detail="Real-time detection is not running.")
    _is_detecting_live = False
    print("Stopping real-time detection...")
    return {"message": "Real-time detection stopping."}

async def _run_live_detection():
    """
    Internal function to manage the real-time detection loop.
    Opens the webcam, reads frames, calls the detection service,
    and handles simulated fall events.
    """
    global _is_detecting_live, _frame_buffer
    cap = cv2.VideoCapture(0) # 0 for default webcam

    if not cap.isOpened():
        print("Error: Could not open video device.")
        _is_detecting_live = False
        return

    frame_count = 0
    fall_trigger_frame = random.randint(5 * 30, 10 * 30) # Simulate fall after 5-10 seconds (at 30 FPS)
    fall_detected_flag = False

    _frame_buffer = [] # Clear buffer for new session

    print("Real-time detection started. Looking for webcam feed...")

    try:
        while _is_detecting_live:
            ret, frame = cap.read()
            if not ret:
                print("Failed to grab frame, exiting real-time detection.")
                break

            # Resize frame for faster processing (optional)
            # frame = cv2.resize(frame, (640, 480))

            # Add frame to buffer
            _frame_buffer.append(frame)
            if len(_frame_buffer) > MAX_BUFFER_SIZE:
                _frame_buffer.pop(0) # Keep buffer size constant

            # Simulate detection
            frame_count += 1
            is_fall = await detection_service.detect_frame(frame) # This is a placeholder call

            if not fall_detected_flag and frame_count >= fall_trigger_frame: # Simulate fall randomly
                is_fall = True # Force a simulated fall

            if is_fall and not fall_detected_flag:
                print(f"Simulated: Fall detected in real-time at frame {frame_count}!")
                fall_detected_flag = True

                # Extract 10-sec clip from buffer
                clip_filename = f"realtime_clip_{uuid.uuid4()}.mp4"
                clip_path = f"app/static/clips/{clip_filename}"

                # Save buffered frames to a video file
                video_utils.save_frames_to_video(_frame_buffer, clip_path, cap.get(cv2.CAP_PROP_FPS))
                print(f"Real-time clip saved to: {clip_path}")

                # Send alert
                alert_message = f"🚨 Real-time Fall detected! View clip: http://localhost:8000/static/clips/{clip_filename}"
                alert_status = await alert_service.send_alert(alert_message, clip_path)

                # Log the detection
                logs.add_log_entry({
                    "timestamp": datetime.now().isoformat(),
                    "mode": "real-time",
                    "clip_path": f"/static/clips/{clip_filename}",
                    "alert_sent": alert_status
                })
                print(f"Real-time detection logged. Alert status: {alert_status}")

                # Reset for next potential detection (if desired, or stop here for a single event)
                # _is_detecting_live = False # Stop after first fall
                fall_trigger_frame = frame_count + random.randint(5 * 30, 10 * 30) # Trigger another fall later
                fall_detected_flag = False # Reset fall flag

            # Display frame (optional, mostly for local dev)
            # cv2.imshow('Nayan360 Live Feed (Simulated)', frame)
            # if cv2.waitKey(1) & 0xFF == ord('q'):
            #     print(" 'q' pressed, stopping real-time detection.")
            #     _is_detecting_live = False
            #     break

            await asyncio.sleep(0.03) # Simulate frame rate (approx 30 FPS)

    except Exception as e:
        print(f"Error during real-time detection: {e}")
    finally:
        cap.release()
        cv2.destroyAllWindows()
        _is_detecting_live = False
        print("Real-time detection stopped.")