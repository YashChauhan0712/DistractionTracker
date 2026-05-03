import time
import json
from datetime import datetime
from config import SESSION_LOG_FILE


class FocusSession:
    def __init__(self):
        self.active = False
        self.start_time = None
        self.start_datetime = None
        self.distraction_counts = {
            "face_missing": 0,
            "head_turned": 0,
            "looking_down": 0,
            "too_far": 0
        }

    def start(self):
        self.active = True
        self.start_time = time.time()
        self.start_datetime = datetime.now()
        self.distraction_counts = {
            "face_missing": 0,
            "head_turned": 0,
            "looking_down": 0,
            "too_far": 0
        }
        print("Focus session started.")

    def end(self):
        if not self.active:
            print("No active focus session.")
            return

        end_time = time.time()
        end_datetime = datetime.now()
        duration = end_time - self.start_time

        session_summary = {
            "start_time": self.start_datetime.strftime("%Y-%m-%d %H:%M:%S"),
            "end_time": end_datetime.strftime("%Y-%m-%d %H:%M:%S"),
            "duration_seconds": round(duration, 2),
            "duration_minutes": round(duration / 60, 2),
            "distraction_counts": self.distraction_counts
        }

        self.save_session_summary(session_summary)

        self.active = False

        print("\nFocus session ended.")
        print(f"Session duration: {duration / 60:.1f} minutes")
        print("Distraction summary:")
        for event_type, count in self.distraction_counts.items():
            print(f"- {event_type}: {count}")

    def record_distraction(self, event_type):
        if self.active and event_type in self.distraction_counts:
            self.distraction_counts[event_type] += 1

    def save_session_summary(self, session_summary):
        try:
            with open(SESSION_LOG_FILE, "r") as file:
                sessions = json.load(file)
        except FileNotFoundError:
            sessions = []
        except json.JSONDecodeError:
            sessions = []

        sessions.append(session_summary)

        with open(SESSION_LOG_FILE, "w") as file:
            json.dump(sessions, file, indent=4)

        print("Session summary saved.")