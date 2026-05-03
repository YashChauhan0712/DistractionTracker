# Distraction Detection App

A computer-vision productivity app that uses a webcam to detect distraction events and send phone notifications during focus sessions.

## Features

- Real-time webcam-based distraction detection
- Detects face missing, head turned, looking down, and being too far from the screen
- Sends phone notifications using ntfy
- Logs distraction events
- Tracks focus sessions
- Saves session summaries
- Streamlit dashboard for viewing focus trends

## Tech Stack

- Python
- OpenCV
- MediaPipe
- Streamlit
- ntfy
- JSON logging

## How It Works

The app uses OpenCV to capture webcam frames and MediaPipe to detect face landmarks. Rule-based logic classifies distraction events and triggers notifications only during active focus sessions.

## How to Run

```bash
pip install -r requirements.txt
python main.py