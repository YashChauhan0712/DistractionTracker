import json
from datetime import datetime
from config import LOG_FILE


def log_distraction_event(event_type, duration):
    event = {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "event": event_type,
        "duration_before_trigger": round(duration, 2)
    }

    try:
        with open(LOG_FILE, "r") as file:
            logs = json.load(file)
    except FileNotFoundError:
        logs = []
    except json.JSONDecodeError:
        logs = []

    logs.append(event)

    with open(LOG_FILE, "w") as file:
        json.dump(logs, file, indent=4)
    
    print("Event logged:", event)