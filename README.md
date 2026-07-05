# Smart Posture Assistant

A MediaPipe-based posture monitoring system that uses computer vision to detect your sitting posture in real time and provides voice reminders to help you build better work habits.

## Features

- **Real-time Posture Scoring** - Analyzes your posture using MediaPipe Pose and calculates a posture score
- **Voice Reminders** - Alerts you with voice feedback when poor posture is detected
- **Pomodoro Timer** - Built-in sedentary reminder that prompts you to stand up and move
- **Background Blur (Privacy Mode)** - Blurs the background to protect your privacy
- **Absence Detection** - Automatically detects when you leave and pauses the timer
- **Health Report** - Generates a posture analysis chart when the program exits
- **Camera Calibration** - Supports Zhang's calibration method to correct lens distortion

## Requirements

- Python 3.8+
- Webcam
- Windows / macOS / Linux

## Getting Started

### 1. Install dependencies

```bash
pip3 install -r requirements.txt
```

### 2. Run the program

**Windows:**
```bash
run.bat
```

**macOS / Linux:**
```bash
chmod +x run.sh
./run.sh
```

Or run manually:
```bash
# Step 1: Camera calibration (optional, corrects lens distortion)
python3 Codes/calibration.py

# Step 2: Start the main program
python3 Codes/main.py
```

## Usage

### Camera Calibration (`calibration.py`)

1. Prepare a **9x6 checkerboard** (printable from online resources)
2. Press `s` to capture calibration samples (at least 10 recommended)
3. Press `q` to finish capturing and compute calibration parameters
4. A `camera_params.npz` file will be generated upon completion

> **Note**: Camera calibration is optional. You can skip this step if you do not have a checkerboard.

### Main Program (`main.py`)

After launching, the system will automatically perform posture calibration. **Maintain a correct sitting posture** for about 3 seconds until calibration is complete.

| Key | Action |
|-----|--------|
| `b` | Toggle background blur (privacy mode) |
| `r` | Reset the sedentary timer (only available when time is up) |
| `q` | Exit the program and generate the report |

## Project Structure

```
HCI_Final_Project/
├── Codes/
│   ├── main.py              # Main entry point
│   ├── calibration.py       # Camera calibration tool
│   ├── posture_score.py     # Posture scoring module
│   ├── posture_history.py   # Posture history tracking
│   ├── ui_painter.py        # UI rendering module
│   ├── voice_assistant.py   # Voice assistant module
│   └── report_generator.py  # Report generator
├── camera_params.npz        # Camera calibration parameters (optional)
├── requirements.txt         # Dependencies
├── run.bat                  # Windows launch script
├── run.sh                   # Unix launch script
└── README.md
```

## Configuration

The following parameters can be adjusted in `Codes/main.py`:

```python
W, H = 1280, 720              # Display resolution
POMODORO_LIMIT_SECONDS = 60   # Sedentary reminder interval (seconds)
LOW_SCORE_THRESHOLD = 70      # Score threshold for posture warnings
WARNING_COOLDOWN = 5.0        # Voice warning cooldown (seconds)
```

## Output Report

When the program exits, it automatically generates:
- **Posture score line chart** - Shows posture changes throughout the session
- **Absence period markers** - Highlights time intervals when you were away

## Dependencies

| Package | Purpose |
|---------|---------|
| opencv-python | Image processing and camera control |
| mediapipe | Human pose detection |
| numpy | Numerical computation |
| pyttsx3 | Local text-to-speech synthesis |
| matplotlib | Report chart generation |

## License

MIT License
