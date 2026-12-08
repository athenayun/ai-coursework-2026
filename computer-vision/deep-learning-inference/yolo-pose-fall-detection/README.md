# YOLOv8 Pose Fall Detection

A computer vision coursework application combining pretrained YOLOv8 pose estimation, multi-person tracking, and rule-based temporal fall alerts.

## Video Demonstration

![YOLOv8 Pose Fall Detection](demos/fall_detection.gif)

The demonstration illustrates multi-person pose estimation,
persistent tracking IDs, posture-based fall detection,
and consecutive-frame alert confirmation.

Green bounding boxes indicate normal status, while red
bounding boxes and a warning banner indicate a detected fall.

## Runtime Verification

- Platform: macOS, Apple Silicon M3
- Inference backend: PyTorch MPS
- Video inference and annotated video export: successful

This is a heuristic demonstration, not a validated
medical or safety monitoring system.

## Features

- Video and webcam inference with automatic or explicit CPU, MPS, or CUDA selection.
- COCO keypoints, skeletons, and persistent tracker IDs.
- Per-person posture and movement history.
- Green normal-state boxes and red fall alerts.
- Annotated MP4 export and optional headless execution.

## Installation

```bash
pip install -r requirements.txt
```

Python 3.11 is recommended. The default model is `yolov8n-pose.pt`.

## Usage

Place a permitted sample video in `assets/input.mp4`.

```bash
python pose_fall_detection.py -f assets/input.mp4 --device mps --no-labels --width 800 --no-display --output-video demos/fall_detection.mp4
```

For webcam inference:

```bash
python pose_fall_detection.py -f 0 --device auto --no-labels
```

Press `q` to exit the display, or Ctrl-C in headless mode.

## Detection Logic

YOLOv8 estimates pose and associates detections with tracker IDs. Each track maintains its own state.

| Indicator | Default behavior |
|---|---|
| Torso angle | Greater than 60 degrees from vertical indicates lying |
| Box width/height | Greater than 1.2 supports lying; if torso angle is available, it must exceed 40 degrees |
| Rapid drop | Center displacement exceeds 35% of reference box height over recent observations |
| Ankle visibility | At least one ankle must be visible to initiate an alert |
| Confirmation | 6 lying observations; normally 3 after a recent rapid drop |
| Recovery | 15 non-lying observations with visible ankles |

Thresholds for angle, ratio, confirmation and recovery are configurable with `--angle-thresh`, `--ratio-thresh`, `--confirm-frames`, and `--recover-frames`.

## GIF Export

```bash
ffmpeg -y -i demos/fall_detection.mp4 -vf "fps=10,scale=800:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" -loop 0 demos/fall_detection.gif
```

## Limitations

This is a heuristic coursework demonstration, not a validated safety or medical monitoring system. Intentional lying, camera movement, occlusion and tracking errors can produce false alerts or missed falls. State is discarded when a track disappears. Frame thresholds depend on video frame rate. No model training or accuracy evaluation is claimed. Runtime verification is pending.

## Licensing

Respect upstream model and dependency licenses and only publish media permitted for redistribution.
