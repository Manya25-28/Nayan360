"""
config.py

This module handles the loading of environment variables for the Nayan360 application.
It uses python-dotenv to load variables from a .env file.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings:
    """
    Configuration settings for the Nayan360 application, loaded from environment variables.
    """
    TWILIO_ACCOUNT_SID: str = os.getenv("TWILIO_ACCOUNT_SID", "ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxx")
    TWILIO_AUTH_TOKEN: str = os.getenv("TWILIO_AUTH_TOKEN", "your_auth_token")
    TWILIO_PHONE_NUMBER: str = os.getenv("TWILIO_PHONE_NUMBER", "+15017122661") # Your Twilio phone number
    ALERT_RECIPIENT_NUMBER: str = os.getenv("ALERT_RECIPIENT_NUMBER", "+1234567890") # Number to send alerts to

settings = Settings()