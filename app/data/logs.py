"""
logs.py

This module provides functions for managing detection logs,
saving them to a JSON file.
"""

import json
import os
from typing import Dict, Any

LOG_FILE = "app/data/logs.json"

def _load_logs() -> list[Dict[str, Any]]:
    """
    Loads existing logs from the JSON file.

    Returns:
        list[Dict[str, Any]]: A list of log entries.
    """
    if not os.path.exists(LOG_FILE) or os.stat(LOG_FILE).st_size == 0:
        return []
    try:
        with open(LOG_FILE, 'r') as f:
            return json.load(f)
    except json.JSONDecodeError:
        print(f"Warning: {LOG_FILE} is corrupted or empty. Starting with an empty log.")
        return []

def _save_logs(logs_data: list[Dict[str, Any]]):
    """
    Saves the current list of log entries to the JSON file.

    Args:
        logs_data (list[Dict[str, Any]]): The list of log entries to save.
    """
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    with open(LOG_FILE, 'w') as f:
        json.dump(logs_data, f, indent=2)

def add_log_entry(entry: Dict[str, Any]):
    """
    Adds a new log entry to the logs.json file.

    Args:
        entry (Dict[str, Any]): The log entry to add.
                                 Expected keys: "timestamp", "mode", "clip_path", "alert_sent".
    """
    logs_data = _load_logs()
    logs_data.append(entry)
    _save_logs(logs_data)
    print(f"Log entry added: {entry}")

def get_all_logs() -> list[Dict[str, Any]]:
    """
    Retrieves all stored log entries.

    Returns:
        list[Dict[str, Any]]: A list of all log entries.
    """
    return _load_logs()

# Ensure the logs directory exists on startup
os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
# Ensure logs.json exists and is a valid JSON array
if not os.path.exists(LOG_FILE) or os.stat(LOG_FILE).st_size == 0:
    with open(LOG_FILE, 'w') as f:
        f.write("[]")