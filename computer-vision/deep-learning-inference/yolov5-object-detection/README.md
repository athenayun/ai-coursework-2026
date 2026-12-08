# YOLOv5 Object Detection & Inference Experiments

A coursework-derived inference application extended with controlled experiments on pretrained YOLOv5s. Supports images, video and webcam input, configurable preprocessing and postprocessing, annotated exports, and per-sample CSV logging. No model training or fine-tuning is performed here.

## Pipeline

```mermaid
flowchart LR
 A[OpenCV BGR input] --> B[RGB conversion] --> C[AutoShape preprocessing] --> D[YOLOv5s inference] --> E[Confidence filtering and NMS] --> F[Predictions] --> G[Annotations and CSV]
```

## Setup

Python 3.11 recommended. Reuse an existing compatible environment or create one:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows activation: `.venv\Scripts\activate`. Tested locally on Apple Silicon with Python 3.11.17, PyTorch 2.15.0, torchvision 0.29.2 and OpenCV 5.1.0 (reported versions). CUDA and Windows execution are not verified. Obtain trusted YOLOv5s weights and review the upstream [YOLOv5 repository](https://github.com/ultralytics/yolov5) and license. Torch Hub may download and execute upstream code; use a reviewed local checkout via `--hub-repo` for reproducibility.

## Usage

```bash
python yolov5_detection.py --help
python yolov5_detection.py -f assets/coffee_cup.mov
python yolov5_detection.py --camera 0
python yolov5_detection.py -f assets/street.jpg --conf 0.25 --size 640 --no-display --output-image screenshots/street.png --csv results/street.csv
```

`--size` controls inference resolution; `--width` controls display/export width. RGB is the default; BGR is retained for the preprocessing comparison. `--device auto` selects CUDA, MPS or CPU according to availability. Press q or Esc to close the display. Use `--output-video` for video export. `prepare_assets.py` extracts stills from the coffee and cat videos and creates a darkened street image (35% pixel intensity).

## What each experiment is trying to teach you

| Experiment | Learning objective | Observed result |
|---|---|---|
| A — Baseline | Validate video and webcam inference | All three inputs ran; coffee and webcam detections were weak |
| B — Color order | Match model preprocessing | Person confidence 0.411 → 0.720; cup still missed |
| C — Confidence | Filter weak predictions | 4, 2, 1, 1 detections at 0.15, 0.25, 0.40, 0.70 |
| D — NMS / classes | Control overlapping boxes and target classes | 38, 40, 55 boxes at IoU 0.20, 0.45, 0.70; 11 person and 17 vehicle predictions in filtered runs |
| E — Resolution | Explore spatial detail and compute tradeoffs | 21, 40, 45 detections at sizes 320, 640, 960 |
| F — Lighting | Explore robustness to intensity shift | 40 → 34 detections under synthetic darkening |
| G — Device | Measure latency and prediction consistency | 3.44× observed MPS speedup across 126 frames |
| H — Failure analysis | Diagnose missed and incorrect detections | Cup failure persists despite preprocessing and threshold changes |

## Performance snapshot

| Backend | Frames | Mean latency (ms) | Sequential throughput (images/s) |
|---|---:|---:|---:|
| CPU | 126 | 63.83 | 15.67 |
| MPS | 126 | 18.54 | 53.93 |

MPS reduced mean pipeline latency by approximately 71%, with CPU fallback enabled. Timing includes color conversion, AutoShape inference/postprocessing, transfer of predictions to CPU and synchronization; excludes decoding, rendering and export. Throughput is reciprocal mean latency, not measured application FPS. This is one video and one run per backend, not a general hardware benchmark.

## Study notebook

[YOLOv5 inference experiments](notebooks/yolov5_inference_experiments.ipynb) contains the detailed theory, commands, charts, interactive illustrations, actual CSV analysis and limitations.

```bash
python -m pip install -r requirements-notebook.txt
jupyter lab notebooks/yolov5_inference_experiments.ipynb
```

## Example outputs

Coffee-cup failure (RGB preprocessing):

![Coffee cup failure](screenshots/rgb.png)

Street-scene outputs can be inspected locally in `screenshots/` (NMS, resolution, class filtering and lighting comparisons). Only publish third-party images, videos and derived annotations after verifying redistribution rights and attribution. Use your own inputs otherwise. Do not commit private webcam footage or model weights without checking their license.

## Limitations

Detection counts and confidence are not accuracy metrics. No annotated ground truth was used, so precision, recall and mAP are not measured. Single-image timings are illustrative, and synthetic darkening is not equivalent to real nighttime capture. The experiments are an educational inference investigation, separate from model-training benchmarks.
