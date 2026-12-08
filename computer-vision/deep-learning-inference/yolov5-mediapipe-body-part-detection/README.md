# YOLOv5 and MediaPipe Body Part Detection

A computer vision application combining YOLOv5 object detection with MediaPipe pose estimation to visualize objects, anatomical landmarks, skeleton connections, and estimated body regions in video sequences.

## Demonstration

![Body Part Detection](demos/body_part_detection.gif)

## Features

- General object detection using pretrained YOLOv5.
- Human pose estimation using MediaPipe Pose Landmarker.
- Visualization of 33 anatomical landmarks.
- Skeleton connections and anatomical landmark labels.
- Estimated body-region labels, including head, torso, arms, hands, thighs, and feet.
- Configurable multi-person pose estimation.
- Landmark visibility and presence filtering.
- Optional pose-only inference.
- Webcam and video input.
- Annotated video export and headless execution.

## Architecture

The application combines two independent inference pipelines:

| Component | Responsibility |
|---|---|
| YOLOv5 | Object detection, bounding boxes, and class confidence |
| MediaPipe Pose Landmarker | Anatomical landmark estimation |
| Custom region logic | Body-region labels derived from landmark coordinates |
| OpenCV | Video processing, visualization, and export |

YOLOv5 and MediaPipe process the same input frame independently. Body-region labels are derived from combinations of visible landmarks rather than a separately trained body-part detection model.

## Project Structure

```text
yolov5-mediapipe-body-part-detection/
├── assets/
│   └── input.mp4
├── demos/
│   ├── body_part_detection.mp4
│   └── body_part_detection.gif
├── screenshots/
├── body_part_detection.py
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

Download the MediaPipe Pose Landmarker model:

```bash
curl -L --fail \
  https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task \
  -o pose_landmarker_lite.task
```

YOLOv5 pretrained weights are loaded through PyTorch Hub.

## Usage

### Video Inference

```bash
python body_part_detection.py \
    -f assets/input.mp4 \
    --device mps \
    --num-poses 2 \
    --width 800
```

### Webcam Inference

```bash
python body_part_detection.py --camera 0
```

### Pose-Only Mode

```bash
python body_part_detection.py \
    -f assets/input.mp4 \
    --pose-only
```

### Export Annotated Video

```bash
python body_part_detection.py \
    -f assets/input.mp4 \
    --device mps \
    --num-poses 2 \
    --width 800 \
    --no-display \
    --output-video demos/body_part_detection.mp4
```

## Command-Line Arguments

| Argument | Description |
|---|---|
| `-m`, `--weights` | YOLOv5 model or custom weights |
| `-f`, `--file` | Input video path |
| `-w`, `--width` | Output display width |
| `--camera` | Webcam index |
| `--pose-model` | MediaPipe model path |
| `--pose-only` | Disable YOLOv5 object detection |
| `--num-poses` | Maximum number of poses |
| `--visibility` | Landmark visibility and presence threshold |
| `--all-landmarks` | Label all 33 landmarks |
| `--no-regions` | Disable estimated body-region labels |
| `--device` | YOLOv5 inference device |
| `--output-video` | Annotated video output path |
| `--no-display` | Disable interactive display |

## GIF Generation

```bash
ffmpeg -y -i demos/body_part_detection.mp4 \
    -vf "fps=10,scale=800:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" \
    -loop 0 demos/body_part_detection.gif
```

## Runtime Verification

- Platform: macOS, Apple Silicon M3
- Python: 3.11
- YOLOv5 inference backend: PyTorch MPS
- Video inference: successful
- Annotated video export: successful
- GIF demonstration: successful

The device argument controls YOLOv5 inference and does not configure the MediaPipe inference backend.

## Limitations

- Object detections and pose landmarks are generated independently without explicit person-level association.
- Body-region labels are estimated from landmarks rather than anatomical segmentation.
- Landmark visibility depends on image quality, subject scale, and occlusion.
- Persistent person identities are not explicitly maintained.
- No quantitative accuracy or performance evaluation has been conducted.

## Scope

Computer vision coursework demonstrating the integration of pretrained object detection and human pose estimation models into a unified video inference application.

No additional model training or fine-tuning was performed.

## References

- [Ultralytics YOLOv5](https://github.com/ultralytics/yolov5)
- [MediaPipe Pose Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker)
- [PyTorch](https://pytorch.org/)
- [OpenCV](https://opencv.org/)

## Licensing

Third-party models and dependencies are subject to their respective upstream licenses. Input footage and derived demonstrations must comply with the original media usage and redistribution terms.