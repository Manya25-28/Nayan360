"""
video_utils.py

This module provides utility functions for video processing,
including extracting clips and saving frames to video files.
It primarily uses OpenCV.
"""

import cv2
import numpy as np
import os
# import moviepy.editor as mp # Optional, for more advanced editing if needed, but OpenCV is sufficient here

def extract_clip_from_video(
    video_path: str,
    output_path: str,
    detection_frame: int,
    duration_seconds: int = 10
):
    """
    Extracts a video clip of a specified duration around a detection frame.
    The clip will start `duration_seconds / 2` before the detection frame
    and end `duration_seconds / 2` after it.

    Args:
        video_path (str): Path to the input video file.
        output_path (str): Path to save the extracted clip.
        detection_frame (int): The frame number where detection occurred.
        duration_seconds (int): Total duration of the clip in seconds.
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error: Could not open video file {video_path}")
        return

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    frames_per_half_duration = int((duration_seconds / 2) * fps)
    start_frame = max(0, detection_frame - frames_per_half_duration)
    end_frame = min(total_frames - 1, detection_frame + frames_per_half_duration)

    # If the clip goes beyond video start/end, adjust
    if end_frame - start_frame + 1 < duration_seconds * fps:
        # Try to extend backwards if too short at end
        if end_frame == total_frames - 1:
            start_frame = max(0, end_frame - int(duration_seconds * fps) + 1)
        # Try to extend forwards if too short at start
        elif start_frame == 0:
            end_frame = min(total_frames - 1, start_frame + int(duration_seconds * fps) - 1)

    fourcc = cv2.VideoWriter_fourcc(*'mp4v') # Codec for .mp4
    out = cv2.VideoWriter(output_path, fourcc, fps, (frame_width, frame_height))

    if not out.isOpened():
        print(f"Error: Could not create video writer for {output_path}")
        cap.release()
        return

    cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
    current_frame_idx = start_frame

    print(f"Extracting frames from {start_frame} to {end_frame} (total {end_frame - start_frame + 1} frames)")

    while cap.isOpened() and current_frame_idx <= end_frame:
        ret, frame = cap.read()
        if not ret:
            break
        out.write(frame)
        current_frame_idx += 1

    cap.release()
    out.release()
    print(f"Video clip saved successfully to {output_path}")


def save_frames_to_video(
    frames: list[np.ndarray],
    output_path: str,
    fps: float
):
    """
    Saves a list of OpenCV frames (numpy arrays) into a video file.

    Args:
        frames (list[np.ndarray]): A list of image frames.
        output_path (str): The path to save the output video file.
        fps (float): Frames per second for the output video.
    """
    if not frames:
        print("Warning: No frames provided to save to video.")
        return

    frame_height, frame_width, _ = frames[0].shape
    fourcc = cv2.VideoWriter_fourcc(*'mp4v') # Codec for .mp4
    out = cv2.VideoWriter(output_path, fourcc, fps, (frame_width, frame_height))

    if not out.isOpened():
        print(f"Error: Could not create video writer for {output_path}")
        return

    for frame in frames:
        out.write(frame)

    out.release()
    print(f"Frames successfully saved to video: {output_path}")