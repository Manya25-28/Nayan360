"""
file_utils.py

This module provides utility functions for file operations,
such as saving uploaded files.
"""

from fastapi import UploadFile
import shutil
import os

async def save_upload_file(upload_file: UploadFile, destination: str):
    """
    Asynchronously saves an uploaded file to a specified destination.

    Args:
        upload_file (UploadFile): The FastAPI UploadFile object.
        destination (str): The full path including filename where the file should be saved.
    """
    os.makedirs(os.path.dirname(destination), exist_ok=True)
    try:
        with open(destination, "wb") as buffer:
            shutil.copyfileobj(upload_file.file, buffer)
        print(f"File '{upload_file.filename}' saved to '{destination}'")
    finally:
        await upload_file.close()