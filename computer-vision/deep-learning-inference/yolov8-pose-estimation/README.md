# YOLOv8 Pose Estimation

A computer vision coursework project exploring multi-person pose estimation using pretrained YOLOv8 models, with controlled inference experiments, CPU/MPS performance benchmarking, and video demonstrations.

## Video Demonstration

![YOLOv8 Video Pose Estimation](demos/pose_video_result.gif)

Multi-person detection, anatomical keypoint estimation, and skeleton visualization on pedestrian footage using Apple Silicon MPS acceleration.

## Project Objectives

- Implement pose estimation for images, videos, and webcam inputs.
- Explore person detection and keypoint confidence thresholds.
- Investigate the impact of input resolution on inference results.
- Examine model behavior under synthetic occlusion.
- Benchmark CPU and MPS inference performance.
- Explore pose prediction stability across consecutive video frames.

## Features

- Pretrained YOLOv8n-pose model
- Multi-person pose estimation
- 17 COCO anatomical keypoints
- Bounding box and skeleton visualization
- Optional anatomical keypoint labels
- Configurable detection and keypoint confidence thresholds
- Configurable inference resolution
- CPU, MPS, and CUDA device selection
- Image and video export
- Per-keypoint prediction CSV export
- Per-frame inference metrics
- Repeated inference performance benchmarking

## Technologies

| Technology | Purpose |
|---|---|
| Python | Application development |
| Ultralytics YOLOv8 | Person detection and pose estimation |
| PyTorch | Deep learning inference |
| OpenCV | Image and video processing |
| Apple MPS | Hardware-accelerated inference |
| FFmpeg | GIF demonstration generation |
| Jupyter Notebook | Experimental analysis |

## Project Structure

```text
yolov8-pose-estimation/
├── assets/
│   ├── baseline.jpg
│   ├── pose_video.mp4
│   └── occlusion/
├── demos/
│   ├── pose_video_result.mp4
│   └── pose_video_result.gif
├── notebooks/
├── notes/
├── results/
├── screenshots/
├── benchmark_pose.py
├── generate_occlusion.py
├── yolov8_pose.py
├── requirements.txt
└── README.md
```

## Installation

Python 3.11 is recommended based on the tested environment.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The application uses `yolov8n-pose.pt` by default. Ultralytics may automatically download the pretrained model weights on first use.

FFmpeg is optional and is used for generating GIF demonstrations.

## Usage

### Image Inference

```bash
python yolov8_pose.py \
    -f assets/baseline.jpg \
    --device mps \
    --size 640 \
    --conf 0.25 \
    --kpt-conf 0.50
```

### Video Inference

```bash
python yolov8_pose.py \
    -f assets/pose_video.mp4 \
    --device mps \
    --size 640 \
    --conf 0.25 \
    --kpt-conf 0.50
```

### Webcam Inference

```bash
python yolov8_pose.py \
    --camera 0 \
    --device auto
```

### Export Annotated Video and Prediction Metrics

```bash
python yolov8_pose.py \
    -f assets/pose_video.mp4 \
    --device mps \
    --conf 0.25 \
    --kpt-conf 0.50 \
    --size 640 \
    --width 1200 \
    --no-display \
    --output-video demos/pose_video_result.mp4 \
    --csv results/video_keypoints.csv \
    --metrics-csv results/video_metrics.csv
```

### Command-Line Arguments

| Argument | Description |
|---|---|
| `-f`, `--file` | Input image or video |
| `--weights` | Pretrained model weights |
| `--camera` | Webcam device index |
| `--device` | auto, cpu, mps, or cuda |
| `--size` | Model inference resolution |
| `--width` | Display and export width |
| `--conf` | Person detection confidence threshold |
| `--kpt-conf` | Keypoint visualization confidence threshold |
| `--iou` | Non-maximum suppression IoU threshold |
| `--labels` | Display anatomical keypoint names |
| `--no-boxes` | Disable bounding boxes |
| `--no-skeleton` | Disable skeleton connections |
| `--no-display` | Run without an interactive display |
| `--output-image` | Export annotated image |
| `--output-video` | Export annotated video |
| `--csv` | Export per-keypoint predictions |
| `--metrics-csv` | Export per-frame inference metrics |

## Pose Estimation Keypoints

YOLOv8n-pose predicts 17 anatomical keypoints following the COCO pose estimation convention.

| Body Region | Keypoints |
|---|---|
| Head | Nose, eyes, ears |
| Upper body | Shoulders, elbows, wrists |
| Lower body | Hips, knees, ankles |

Each keypoint includes spatial coordinates and a confidence score. Confidence filtering controls which predicted keypoints are retained for visualization.

## Inference Experiments

The experiments investigate pretrained model behavior under different inference configurations without modifying or retraining the model.

| Experiment | Focus |
|---|---|
| A — Baseline Inference | Establish reference predictions |
| B — Detection Confidence | Person detection threshold sensitivity |
| C — Keypoint Confidence | Keypoint retention and skeleton visibility |
| D — Input Resolution | Resolution, detection counts, and latency |
| E — Occlusion Robustness | Prediction behavior under partial obstruction |
| F — Performance Benchmark | CPU versus MPS inference performance |
| G — Video Inference and Temporal Consistency | Sequential pose visualization and qualitative stability |

### A — Baseline Inference

The baseline experiment establishes a reference configuration for subsequent comparisons.

| Parameter | Value |
|---|---|
| Model | YOLOv8n-pose |
| Device | MPS |
| Input resolution | 640 |
| Detection confidence | 0.25 |
| Keypoint confidence | 0.50 |
| Detected persons | 8 |
| Retained keypoints | 104 |

### B — Detection Confidence

Different person detection confidence thresholds were evaluated to investigate their effects on person detection and pose prediction retention.

Lower thresholds may retain more uncertain detections, while higher thresholds may remove low-confidence predictions, including partially visible or distant pedestrians.

### C — Keypoint Confidence

The person detection threshold and input resolution were held constant while varying the keypoint confidence threshold.

| Keypoint Confidence | Detected Persons | Retained Keypoints |
|---:|---:|---:|
| 0.15 | 8 | 131 |
| 0.25 | 8 | 125 |
| 0.50 | 8 | 104 |
| 0.70 | 8 | 83 |
| 0.90 | 8 | 62 |

Increasing the keypoint confidence threshold reduced the number of retained keypoints without changing the number of detected persons.

This demonstrates the distinction between person detection confidence and individual keypoint confidence.

### D — Input Resolution

Different inference resolutions were evaluated using the same baseline image.

| Input Size | Detected Persons | Retained Keypoints |
|---:|---:|---:|
| 320 | 4 | 54 |
| 480 | 6 | 78 |
| 640 | 8 | 104 |
| 960 | 10 | 122 |
| 1280 | 11 | 142 |

Higher input resolutions retained more person detections and keypoints in the selected test image, particularly for smaller or more distant subjects.

These counts do not independently establish detection accuracy.

### E — Occlusion Robustness

Synthetic occlusion was introduced by masking different body regions in the baseline image.

| Occlusion Type | Detected Persons | Retained Keypoints |
|---|---:|---:|
| Baseline | 8 | 104 |
| Head | 8 | 97 |
| Upper body | 8 | 89 |
| Lower body | 8 | 103 |
| Large occlusion | 7 | 83 |

The experiment illustrates how partial obstruction affects keypoint retention and person detection.

The results are specific to the selected image and synthetic occlusion configurations.

### F — CPU vs. MPS Performance Benchmark

Inference performance was evaluated on an Apple Silicon M3 system using repeated CPU and MPS inference measurements.

#### Experimental Configuration

- Model: YOLOv8n-pose
- Hardware: Apple Silicon M3
- Devices: CPU and MPS
- Warm-up iterations: 20 per configuration
- Measured iterations: 100 per configuration
- Total measured iterations: 800
- Detection confidence: 0.25
- Keypoint confidence: 0.50

#### Benchmark Execution

```bash
python benchmark_pose.py \
    -f assets/baseline.jpg \
    --devices cpu mps \
    --sizes 320 640 960 1280 \
    --warmup 20 \
    --iterations 100 \
    --conf 0.25 \
    --kpt-conf 0.50 \
    --output-dir results/benchmark
```

#### Benchmark Results

| Input Size | CPU Mean (ms) | MPS Mean (ms) | MPS Speedup |
|---:|---:|---:|---:|
| 320 | 9.12 | 7.87 | 1.16x |
| 640 | 27.30 | 18.12 | 1.51x |
| 960 | 61.85 | 19.12 | 3.23x |
| 1280 | 97.76 | 24.44 | 4.00x |

#### Key Findings

- MPS acceleration became more pronounced at higher input resolutions.
- At resolution 1280, MPS achieved approximately 4x speedup over the tested CPU configuration.
- CPU and MPS produced matching person detection and retained keypoint counts at each tested resolution.
- Higher input resolutions increased computational cost, particularly for CPU inference.

#### Benchmark Analysis

The analysis notebook covers latency distributions, percentile latency, estimated throughput, hardware acceleration, and resolution scaling.

[View Performance Benchmark Notebook](notebooks/F_performance_benchmark.ipynb)

The benchmark measures repeated inference on a single image. It does not represent maximum CPU performance or end-to-end video processing throughput.

### G — Video Inference and Temporal Consistency

The final experiment extends static-image pose estimation to consecutive video frames.

#### Experimental Configuration

| Parameter | Value |
|---|---|
| Device | MPS |
| Input resolution | 640 |
| Detection confidence | 0.25 |
| Keypoint confidence | 0.50 |

#### Temporal Consistency

Temporal consistency refers to the stability of predictions across consecutive video frames.

The video demonstration supports qualitative examination of:

- Person detection continuity
- Keypoint position stability
- Skeleton continuity
- Prediction flickering
- Temporary detection loss
- Pose estimation under changing occlusion

The current implementation processes frames independently. Persistent person tracking and temporal smoothing are not implemented.

Per-frame metrics and keypoint coordinates are exported to support future quantitative temporal analysis. Numerical temporal consistency metrics have not been calculated.

[View Video Inference Notes](notes/G_video_inference.md)

#### GIF Generation

```bash
ffmpeg -y -i demos/pose_video_result.mp4 \
    -vf "fps=10,scale=800:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" \
    -loop 0 \
    demos/pose_video_result.gif
```

## Generated Results

The application supports exporting:

- Annotated images and videos
- Animated GIF demonstrations
- Per-keypoint prediction coordinates and confidence scores
- Per-frame detection counts and inference latency
- Individual benchmark measurements
- Benchmark summary statistics
- CPU/MPS performance comparisons
- Benchmark environment information

## Limitations

- This project uses pretrained models without additional training or fine-tuning.
- Static-image experiments use a limited number of test inputs.
- Ground-truth annotations are not available for quantitative accuracy evaluation.
- Detection and keypoint counts should not be interpreted as precision or recall.
- Hardware benchmarking is specific to the tested environment and configuration.
- Video inference does not implement persistent identity tracking or temporal smoothing.
- Temporal consistency is explored qualitatively rather than quantitatively.

## Project Scope

This project was developed as part of computer vision coursework and extended with controlled inference experiments, reproducible performance benchmarking, and structured documentation.

Its primary focus is understanding pretrained pose estimation behavior, inference configuration trade-offs, and hardware acceleration.

## References

- [Ultralytics YOLO Pose Estimation](https://docs.ultralytics.com/tasks/pose/)
- [COCO Dataset](https://cocodataset.org/)
- [PyTorch MPS Backend](https://docs.pytorch.org/docs/stable/notes/mps.html)
- [OpenCV](https://opencv.org/)
- [FFmpeg](https://ffmpeg.org/)

## Licensing

Pretrained model weights and third-party dependencies are subject to their respective upstream licenses.

Input images and videos remain subject to their original ownership and usage conditions. Only media permitted for redistribution should be included in the public repository.