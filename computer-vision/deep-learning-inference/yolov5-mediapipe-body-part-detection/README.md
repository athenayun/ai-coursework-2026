# YOLOv5 and MediaPipe Body Part Detection

Combined object detection and MediaPipe pose landmarks, with an optional pose-only mode.

## Installation

Use a local Python environment (Python 3.11 is a suggested starting point). From this project directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows, activate with `.venv\Scripts\activate` instead. Platform compatibility has not been verified.

## Usage

Place your own sample inputs in `assets/` and adjust filenames as needed.

```bash
python body_part_detection.py -f assets/input.mp4 --pose-model pose_landmarker_lite.task
```

Obtain `pose_landmarker_lite.task` from the official MediaPipe Pose Landmarker model distribution. YOLOv5 uses Torch Hub. Review model licenses.

## Example results

Screenshots will be added after local testing.

## Scope

Coursework implementation; runtime verification pending. No model-training or performance claims are made.
