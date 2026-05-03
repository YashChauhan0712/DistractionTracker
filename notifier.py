import requests
from config import NTFY_TOPIC

def send_notification(title, message, priority="default"):
    try:
        requests.post(
            f"https://ntfy.sh/{NTFY_TOPIC}",
            data=message.encode("utf-8"),
            headers={
                "Title": title,
                "Priority": priority
            }
        )
        print("Notification sent:", message)
    except Exception as e:
        print("Notification failed", e)