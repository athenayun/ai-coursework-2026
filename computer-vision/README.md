# Computer Vision

A collection of 15 computer vision applications developed and extended from AI coursework, covering classical image processing, geometric estimation, pretrained deep learning inference, and integrated visual recognition systems.

The collection emphasizes reproducible implementations, configurable processing pipelines, technical experimentation, and visual demonstrations.

## Project Categories

| Category | Applications | Technical Focus |
|---|---:|---|
| [OpenCV — Classical Computer Vision](opencv/) | 9 | Image processing, segmentation, feature extraction, registration, and geometric estimation |
| [Deep Learning Inference](deep-learning-inference/) | 6 | Object detection, pose estimation, facial landmarks, OCR, and integrated inference pipelines |

## Applications

### Classical Computer Vision

| Application | Core Techniques |
|---|---|
| [Image Processing](opencv/image-processing/) | Spatial filtering, resizing, and geometric transformations |
| [Foreground Segmentation](opencv/foreground-segmentation/) | GrabCut and foreground extraction |
| [QR and Barcode Detection](opencv/qr-barcode-detection/) | Code recognition and geometric localization |
| [Motion Detection](opencv/motion-detection/) | Background subtraction and contour analysis |
| [Color Detection](opencv/color-detection/) | HSV thresholding and color segmentation |
| [Image Comparison](opencv/image-comparison/) | SIFT, RANSAC, image registration, and SSIM |
| [Image Stitching](opencv/image-stitching/) | Feature matching and geometric alignment |
| [Lane Detection](opencv/lane-detection/) | Edge detection, Hough transform, and temporal smoothing |
| [Vanishing Point Detection](opencv/vanishing-point-detection/) | Line intersections and robust geometric estimation |

### Deep Learning Inference

| Application | Core Techniques |
|---|---|
| [YOLOv5 Object Detection](deep-learning-inference/yolov5-object-detection/) | Pretrained object detection and visual inference |
| [YOLOv8 Pose Estimation](deep-learning-inference/yolov8-pose-estimation/) | Human keypoint estimation, confidence filtering, and inference benchmarking |
| [YOLO Pose Fall Detection](deep-learning-inference/yolo-pose-fall-detection/) | Pose-based geometric analysis, tracking, and temporal alert logic |
| [YOLOv5 and MediaPipe Body Part Detection](deep-learning-inference/yolov5-mediapipe-body-part-detection/) | Combined object detection, pose landmarks, and anatomical region estimation |
| [MediaPipe Face Landmark Detection](deep-learning-inference/mediapipe-face-landmark-detection/) | Multi-face landmark estimation, facial mesh, and iris visualization |
| [YOLO License Plate Recognition](deep-learning-inference/yolo-license-plate-recognition/) | License plate localization and optical character recognition |

## Technical Competencies

### Classical Computer Vision

- Image preprocessing and spatial filtering
- Color-space transformations and segmentation
- Feature extraction and matching
- Image registration and reconstruction
- Geometric and statistical estimation
- Motion analysis and temporal smoothing

### Deep Learning Inference

- Pretrained model integration
- Object detection and human pose estimation
- Facial landmark estimation
- Optical character recognition
- Confidence-based prediction filtering
- Multi-model inference pipelines
- Tracking and temporal decision logic

### Computer Vision Engineering

- Configurable command-line interfaces
- Image, video, and webcam processing
- Annotated image and video export
- Headless inference
- Hardware-aware device selection
- CPU and Apple Silicon MPS inference benchmarking
- Reproducible execution workflows
- Technical documentation and visual demonstrations

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Image Processing | OpenCV, NumPy, Scikit-image |
| Deep Learning | PyTorch, YOLOv5, Ultralytics YOLO |
| Landmark Estimation | MediaPipe |
| Recognition | FastPlateOCR, Pyzbar, ZBar |
| Inference Runtime | PyTorch MPS, ONNX Runtime |
| Experimentation | Jupyter Notebook, Matplotlib |
| Media Processing | FFmpeg |

## Repository Structure

```text
computer-vision/
├── opencv/
│   ├── color-detection/
│   ├── foreground-segmentation/
│   ├── image-comparison/
│   ├── image-processing/
│   ├── image-stitching/
│   ├── lane-detection/
│   ├── motion-detection/
│   ├── qr-barcode-detection/
│   ├── vanishing-point-detection/
│   └── README.md
├── deep-learning-inference/
│   ├── mediapipe-face-landmark-detection/
│   ├── yolo-license-plate-recognition/
│   ├── yolo-pose-fall-detection/
│   ├── yolov5-mediapipe-body-part-detection/
│   ├── yolov5-object-detection/
│   ├── yolov8-pose-estimation/
│   └── README.md
└── README.md
```

## Installation and Usage

Each application maintains its own dependencies and execution instructions.

Navigate to the corresponding application directory and install its requirements:

```bash
pip install -r requirements.txt
```

Refer to the individual README for model downloads, input preparation, supported arguments, execution commands, and demonstration results.

## Development and Verification

The applications were reorganized, extended, documented, and locally tested as part of a computer vision coursework portfolio.

Individual applications include relevant combinations of:

- Execution screenshots
- Image and video demonstrations
- GIF visualizations
- Controlled experiments
- Parameter sensitivity analysis
- Inference performance measurements
- Technical explanations
- Implementation limitations

The primary development environment is macOS on Apple Silicon with Python 3.11. Cross-platform compatibility has not been comprehensively validated.

## Scope and Limitations

This collection focuses on classical computer vision algorithms and pretrained deep learning inference rather than end-to-end model training.

Selected applications include inference benchmarking and qualitative evaluation. Dedicated model-training and machine learning engineering experiments are maintained separately.

These implementations are intended for technical learning, experimentation, and portfolio demonstrations. They are not production-validated industrial inspection, autonomous driving, medical, or surveillance systems.

## Licensing

Third-party libraries, pretrained models, datasets, and demonstration media remain subject to their respective licenses and redistribution requirements.

Refer to individual application documentation for additional information.