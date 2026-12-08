# YOLO License Plate Recognition

YOLO plate localization and fast-plate-ocr recognition.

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
python plate_recognition.py -f assets/input.mp4 -w license_plate_detector.pt
```

Requires the original compatible `license_plate_detector.pt` checkpoint, not included. Its exact YOLO version and provenance are unverified. OCR uses `cct-xs-v1-global-model`. Verify OCR package compatibility and model licenses; use authorized sample footage.

## Example results

Screenshots will be added after local testing.

## Scope

Coursework implementation; runtime verification pending. No model-training or performance claims are made.
