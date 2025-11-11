"""
clip_service.py

This module contains functions for extracting video clips from larger video files
or from buffered frames, primarily using OpenCV and MoviePy.
"""

# MoviePy might be overkill for simple frame extraction, OpenCV is generally faster
# We'll use video_utils for the actual implementation to keep it central.

from app.utils import video_utils
import numpy as np
import cv2

async def extract_clip_for_upload(video_path: str, output_path: str, detection_frame: int, duration_seconds: int = 10):
    """
    Extracts a 10-second video clip from an uploaded video file around a specific detection frame.
    (5 seconds before and 5 seconds after the detection frame).

    Args:
        video_path (str): The path to the source video file.
        output_path (str): The path where the extracted clip will be saved.
        detection_frame (int): The frame number where the fall was detected.
        duration_seconds (int): The total duration of the clip in seconds.
    """
    print(f"Clip Service: Initiating clip extraction from {video_path} around frame {detection_frame}")
    # This directly calls the video_utils function.
    video_utils.extract_clip_from_video(video_path, output_path, detection_frame, duration_seconds)
    print(f"Clip saved to {output_path}")

async def simulate_dump_realtime_buffer(frame_buffer: list[np.ndarray], output_path: str, fps: float):
    """
    Simulates dumping the last 10 seconds of buffered frames to a local video clip.
    This is used for real-time detection mode where frames are continuously buffered.

    Args:
        frame_buffer (list[np.ndarray]): A list of OpenCV frames (numpy arrays).
        output_path (str): The path where the extracted clip will be saved.
        fps (float): Frames per second of the video.
    """
    print(f"Clip Service: Simulating dumping {len(frame_buffer)} buffered frames to {output_path}")
    # This directly calls the video_utils function.
    video_utils.save_frames_to_video(frame_buffer, output_path, fps)
    print(f"Real-time clip saved to {output_path}")