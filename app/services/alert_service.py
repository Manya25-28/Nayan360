"""
alert_service.py

This module provides functionality to send alerts, primarily using Twilio.
It handles SMS notifications with optional links to video clips.
"""

from twilio.rest import Client
from app.config import settings
import asyncio

async def send_alert(message: str, clip_path: str | None = None) -> bool:
    """
    Sends an alert message via Twilio SMS.
    If Twilio credentials are not set, it will print a dummy message.

    Args:
        message (str): The main alert message to send.
        clip_path (str | None): Optional path to a generated video clip, which can be linked in the message.
                                 Note: For Twilio to access, this path needs to be publicly accessible URL.
                                 For local testing, we just print the local path.

    Returns:
        bool: True if the alert was sent (or simulated successfully), False otherwise.
    """
    print(f"\nAlert Service: Attempting to send alert...")
    
    # Simulate network delay for sending SMS
    await asyncio.sleep(2)

    if settings.TWILIO_ACCOUNT_SID == "ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxx" or \
       settings.TWILIO_AUTH_TOKEN == "your_auth_token":
        print("--- Twilio credentials not fully configured. Simulating SMS send. ---")
        print(f"SIMULATED SMS to {settings.ALERT_RECIPIENT_NUMBER}:")
        print(f"  Message: {message}")
        if clip_path:
            print(f"  (Local clip path for reference: {clip_path})")
        print("--- End of simulated SMS ---")
        return True # Simulate success
    else:
        try:
            client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
            
            # Construct message with public URL if clip path provided
            full_message = message
            if clip_path:
                # In a real deployment, 'clip_path' would be transformed into a public URL
                # e.g., using ngrok for local testing or hosted on a cloud storage.
                # For this hackathon skeleton, we just include the local URL path.
                public_clip_url = f"http://your-server-ip:8000{clip_path}" # Placeholder
                full_message += f"\nWatch here: {public_clip_url}"
                
            message_instance = client.messages.create(
                to=settings.ALERT_RECIPIENT_NUMBER,
                from_=settings.TWILIO_PHONE_NUMBER,
                body=full_message
            )
            print(f"SMS sent successfully! Message SID: {message_instance.sid}")
            return True
        except Exception as e:
            print(f"Error sending SMS via Twilio: {e}")
            return False