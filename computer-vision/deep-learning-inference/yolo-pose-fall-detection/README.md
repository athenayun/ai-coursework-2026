# YOLOv8 Pose Fall Detection

Pose-based fall alerts using torso angle, bounding-box ratio and consecutive-frame thresholds.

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
python pose_fall_detection.py -f assets/input.mp4
```

Default model: `yolov8n-pose.pt`. This is a heuristic demonstration, not a validated safety system. Review upstream license.

## Example results

Screenshots will be added after local testing.

## Scope

Coursework implementation; runtime verification pending. No model-training or performance claims are made.
