# Real-Time Computer Vision Pipeline

A real-time pose detection pipeline that lets you control **Geometry Dash** using body gestures captured via webcam, powered by [MediaPipe](https://google.github.io/mediapipe/) and OpenCV.

## How It Works

The pipeline uses MediaPipe's pose estimation model to track your body landmarks in real time. Two gestures are mapped to in-game actions:

| Gesture | Action |
|---|---|
| **Both arms fully extended** (T-pose) | Hold `Space` |
| **Right arm punch** (cock → thrust forward) | Tap `Space` (jump) |
| **Arms at rest / close to body** | No input |

## Requirements

- Python 3.8+
- Webcam
- Windows OS (required for `pydirectinput`)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

Press `q` to quit.

## Configuration

Key constants in `main.py` you can tune:

| Constant | Default | Description |
|---|---|---|
| `COOLDOWN_FRAMES` | `15` | Frames to wait between jumps |
| `PUNCH_THRESHOLD` | `-0.05` | Z-axis delta required to register a punch |
| `MIN_VELOCITY` | `0.02` | Minimum wrist speed to trigger jump |
| `EXTENSION_ANGLE_THRESHOLD` | `160°` | Arm angle considered "fully extended" |
| `ARM_CLOSE_THRESHOLD` | `0.15` | Normalized distance for "arms at rest" |

## Tech Stack

- [OpenCV](https://opencv.org/) — video capture and display
- [MediaPipe](https://google.github.io/mediapipe/) — real-time pose estimation
- [pydirectinput](https://github.com/learncodebygaming/pydirectinput) — DirectInput keyboard simulation
- [NumPy](https://numpy.org/) — vector math for angle calculation
