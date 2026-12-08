# MediaPipe Face Landmark Detection

A computer vision application for facial landmark estimation and mesh visualization using the MediaPipe Face Landmarker Tasks API and OpenCV.

## Demonstration

![Face Landmark Detection](demos/face_landmark_detection.gif)

## Features

- Estimation of 478 facial landmarks per detected face.
- Facial mesh tessellation and contour visualization.
- Optional iris connection visualization.
- Configurable multi-face detection.
- Webcam and video inference.
- Aspect-ratio-preserving frame resizing.
- Annotated video export.
- Headless inference.
- Timestamp-aware video processing.

## Project Structure

```text
mediapipe-face-landmark-detection/
├── assets/
│   └── input.mp4
├── demos/
│   ├── face_landmark_detection.mp4
│   └── face_landmark_detection.gif
├── screenshots/
├── face_landmark_detection.py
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

Download the pretrained MediaPipe Face Landmarker model:

```bash
curl -L --fail \
  https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task \
  -o face_landmarker.task
```

## Usage

### Webcam Inference

```bash
python face_landmark_detection.py --camera 0 --refine
```

### Single-Face Video Inference

```bash
python face_landmark_detection.py \
    -f assets/input.mp4 \
    --refine \
    --width 800
```

### Multi-Face Video Inference

```bash
python face_landmark_detection.py \
    -f assets/input.mp4 \
    --num_faces 2 \
    --refine \
    --width 800
```

### Export Annotated Video

```bash
python face_landmark_detection.py \
    -f assets/input.mp4 \
    --num_faces 2 \
    --refine \
    --width 800 \
    --no-display \
    --output-video demos/face_landmark_detection.mp4
```

## Command-Line Arguments

| Argument | Description |
|---|---|
| `-f`, `--file` | Input video path |
| `-n`, `--num_faces` | Maximum number of faces (default: 1) |
| `-w`, `--width` | Output frame width |
| `--refine` | Enable iris connection visualization |
| `--model` | MediaPipe Face Landmarker model path |
| `--camera` | Webcam index (default: 0) |
| `--output-video` | Annotated video output path |
| `--no-display` | Disable interactive display |

## Implementation

The application uses the modern MediaPipe Tasks API rather than the legacy Face Mesh Solutions API.

The inference pipeline consists of:

1. Capture video frames using OpenCV.
2. Convert BGR frames to RGB.
3. Generate monotonically increasing frame timestamps.
4. Perform facial landmark estimation using MediaPipe Face Landmarker in VIDEO mode.
5. Convert normalized landmark coordinates into pixel coordinates.
6. Render facial mesh connections, contours, and optional iris connections.
7. Display or export annotated frames.

The pretrained model estimates 478 landmarks. The `--refine` argument controls iris visualization rather than changing the number of predicted landmarks.

## GIF Generation

```bash
ffmpeg -y -i demos/face_landmark_detection.mp4 \
    -vf "fps=10,scale=800:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" \
    -loop 0 demos/face_landmark_detection.gif
```

## Runtime Verification

- Platform: macOS, Apple Silicon M3
- Python: 3.11
- Single-face video inference: successful
- Multi-face video inference: successful
- Annotated video export: successful
- GIF demonstration: successful

## Limitations

- Landmark estimation quality depends on lighting, facial orientation, image resolution, and occlusion.
- The maximum number of detectable faces is configurable.
- Persistent face identities are not explicitly maintained.
- Facial landmarks do not constitute facial recognition or identity verification.
- No quantitative accuracy or performance evaluation has been conducted.

## Scope

Computer vision coursework demonstrating pretrained facial landmark estimation, multi-face inference, and video visualization.

No additional model training or fine-tuning was performed.

## References

- [MediaPipe Face Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker)
- [MediaPipe](https://github.com/google-ai-edge/mediapipe)
- [OpenCV](https://opencv.org/)
- [Sample Video Source](https://github.com/imanebenraya/Face-Mesh-Detection)

## Licensing

Third-party models, dependencies, and demonstration footage are subject to their respective upstream licenses and redistribution terms.