# YOLO License Plate Recognition

A computer vision application combining YOLO-based license plate detection with FastPlateOCR for automatic license plate recognition (ALPR) in images and video sequences.

## Demonstration

![License Plate Recognition](demos/plate_recognition.gif)

## Features

- License plate localization using a specialized pretrained YOLO detector.
- Character recognition using FastPlateOCR.
- Automatic and configurable inference device selection.
- Detection confidence filtering.
- License plate cropping with boundary padding.
- Recognized text normalization.
- Cumulative recognition confirmation across video frames.
- Image, video, and webcam inference.
- Annotated image and video export.
- Headless execution.

## Architecture

The application implements a two-stage inference pipeline:

| Component | Responsibility |
|---|---|
| YOLO | License plate detection and localization |
| FastPlateOCR | License plate character recognition |
| ONNX Runtime | OCR model inference |
| PyTorch | YOLO model inference and device management |
| OpenCV | Image processing, video capture, visualization, and export |

### Inference Pipeline

1. Capture an image or video frame.
2. Resize the input while preserving its aspect ratio.
3. Detect license plates using YOLO.
4. Extract detected license plate regions with boundary padding.
5. Perform character recognition using FastPlateOCR.
6. Normalize recognized license plate text.
7. Apply cumulative recognition confirmation for video input.
8. Render bounding boxes and recognized text.
9. Display or export the annotated results.

## Project Structure

```text
yolo-license-plate-recognition/
├── assets/
│   └── input.mp4
├── demos/
│   ├── plate_recognition.mp4
│   └── plate_recognition.gif
├── screenshots/
├── plate_recognition.py
├── requirements.txt
└── README.md
```

## Installation

Python 3.11 is recommended.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Model Requirements

The application requires a compatible pretrained YOLO license plate detection checkpoint:

```text
license_plate_detector.pt
```

Place the checkpoint in the application directory or specify its location using the `--weights` argument.

The detector checkpoint is not included in this repository. Its original training dataset, exact YOLO architecture version, and provenance have not been independently verified.

FastPlateOCR uses the pretrained `cct-xs-v1-global-model` recognition model.

### Inference Backends

| Platform | YOLO Backend | OCR Backend |
|---|---|---|
| Apple Silicon | PyTorch MPS | CoreML when available, or CPU |
| NVIDIA GPU | CUDA | CPU |
| CPU-only environment | CPU | CPU |

Backend availability depends on the installed PyTorch and ONNX Runtime distributions.

## Usage

### Video Inference

```bash
python plate_recognition.py \
    -f assets/input.mp4 \
    -w license_plate_detector.pt \
    --device mps \
    --scale 800
```

### Webcam Inference

```bash
python plate_recognition.py
```

### Image Inference and Export

```bash
python plate_recognition.py \
    -f assets/input.jpg \
    -w license_plate_detector.pt \
    --device mps \
    --no-display \
    --output-image demos/plate_recognition.jpg
```

### Annotated Video Export

```bash
python plate_recognition.py \
    -f assets/input.mp4 \
    -w license_plate_detector.pt \
    --device mps \
    --scale 800 \
    --no-display \
    --output-video demos/plate_recognition.mp4
```

Use `--help` to view all available command-line arguments.

## Recognition Confirmation

For video inference, recognized license plate strings are counted cumulatively across processed frames.

A recognized string must be observed at least twice before being displayed as confirmed text. This heuristic helps suppress some isolated OCR predictions.

It does not implement persistent vehicle tracking, consecutive-frame verification, or track-specific recognition histories.

## GIF Generation

```bash
ffmpeg -y -i demos/plate_recognition.mp4 \
    -vf "fps=10,scale=800:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" \
    -loop 0 demos/plate_recognition.gif
```

## Runtime Verification

- Platform: macOS, Apple Silicon M3
- Python: 3.11
- YOLO inference backend: PyTorch MPS
- Video inference and export: successful
- GIF demonstration: successful

Cross-platform execution has not been independently verified.

## Limitations

- Detection performance depends on the supplied YOLO checkpoint.
- OCR quality depends on plate resolution, viewing angle, lighting, motion blur, and regional plate formats.
- Cumulative recognition confirmation does not guarantee recognition correctness.
- Persistent vehicle identities are not explicitly maintained.
- No quantitative detection accuracy, OCR accuracy, or performance benchmarking has been conducted.

## Scope

Computer vision coursework demonstrating the integration of pretrained object detection and optical character recognition models into an end-to-end license plate recognition application.

No additional model training or fine-tuning was performed.

## References

- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics)
- [FastPlateOCR](https://github.com/ankandrew/fast-plate-ocr)
- [ONNX Runtime](https://onnxruntime.ai/)
- [PyTorch](https://pytorch.org/)
- [OpenCV](https://opencv.org/)

## Licensing and Responsible Use

Third-party models, dependencies, and demonstration footage are subject to their respective licenses and redistribution terms.

Use authorized footage and respect applicable privacy requirements when processing or publishing recognizable license plate information.