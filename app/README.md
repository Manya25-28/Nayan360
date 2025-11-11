# Nayan360 Fall Detection System Backend

## Overview

Nayan360 is a hackathon project designed to detect falls using video analysis. This backend provides the core services for processing video uploads and initiating real-time detection via webcam, simulating fall detection, extracting incident clips, and sending alerts. It's built with FastAPI (Python) for a fast, asynchronous, and robust API.

## Features

- **Video Upload Detection**: Upload `.mp4` or `.avi` files for server-side fall detection.
- **Real-Time Detection**: Initiate live fall detection using a connected webcam (OpenCV).
- **Dummy Detection Simulation**: Placeholder logic simulates fall detection events, ready for ML model integration.
- **Incident Clip Extraction**: Automatically extracts 10-second video clips around detected fall events.
- **Twilio Alerting**: Sends SMS alerts to a designated phone number upon fall detection, including a link to the incident clip.
- **Detection Logging**: All fall detection events are logged to a JSON file for historical tracking.

## Backend Workflow

### 1. Video Upload Mode

1.  A user sends a POST request to `/api/v1/upload/` with a video file (`.mp4` or `.avi`).
2.  The backend saves the video to the `uploads/` directory.
3.  A background task is initiated to process