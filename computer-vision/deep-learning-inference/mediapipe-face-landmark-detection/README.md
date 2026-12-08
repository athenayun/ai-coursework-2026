# MediaPipe Face Landmark Detection

Face mesh landmark estimation with optional refined landmarks.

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
python face_landmark_detection.py -f assets/input.mp4 --refine
```

Uses the legacy `mp.solutions.face_mesh` API; the suggested MediaPipe version is not runtime-tested. Use consented or licensed sample footage.

## Example results

Screenshots will be added after local testing.

## Scope

Coursework implementation; runtime verification pending. No model-training or performance claims are made.
