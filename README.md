# Hand Gesture Control

A real-time hand gesture tracking application that allows you to control your macOS system (volume, media, windows) using computer vision. Built with **OpenCV** and **MediaPipe**.

## Features

This system tracks both hands using a webcam and maps specific gestures to system actions:

### 👋 Right Hand: Volume Control
- **Pinch & Hold**: Adjust system volume by changing the distance between your Thumb and Index finger.
  - **Pinch Out**: Increase Volume
  - **Pinch In**: Decrease Volume

### 🤚 Left Hand: Commander (Media & System)
- **Open Palm**: ⏯ Play/Pause Media
- **Peace Sign (✌️)**: 🔍 Open Spotlight Search
- **Rock Sign (🤘)**: 🔇 Mute System Audio
- **Swipe Gestures**:
  - **Swipe Right**: ⏭ Next Track
  - **Swipe Left**: ⏮ Previous Track
  - **Swipe Up**: Mission Control
  - **Swipe Down**: Show Desktop

## Requirements
- macOS (for system control features)
- Python 3.9+ (Python 3.9 recommended for MediaPipe compatibility)
- Webcam

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/kaustubh2708/gestures-tracker.git
   cd gestures-tracker
   ```

2. **Create a Virtual Environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the application:
   ```bash
   python main.py
   ```
2. Grant **Camera Access** to your terminal if prompted.
3. The video feed will open. Raise your hands to control the system!
4. Press **`q`** to exit the application.

## Troubleshooting
- **Camera Error**: Ensure your terminal has Camera permissions in *System Settings > Privacy & Security > Camera*.
- **MediaPipe Error**: If you encounter an `AttributeError` regarding `mp.solutions`, ensure you are using a compatible `mediapipe` version (e.g., `0.10.9`) or Python 3.9.

## License
MIT
