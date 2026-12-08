# Deep Learning Inference

A collection of pretrained deep learning inference applications developed and extended from AI coursework, focusing on object detection, human pose estimation, facial landmarks, optical character recognition, and integrated computer vision pipelines.

The applications explore practical model integration, inference configuration, visualization, hardware-aware execution, and temporal decision logic without additional model training.

## Applications

| Application | Core Techniques | Application Scenario |
|---|---|---|
| [YOLOv5 Object Detection](yolov5-object-detection/) | Pretrained YOLOv5, bounding-box prediction, confidence filtering | General object recognition |
| [YOLOv8 Pose Estimation](yolov8-pose-estimation/) | Human keypoints, confidence filtering, CPU/MPS benchmarking, video inference | Human pose analysis |
| [YOLO Pose Fall Detection](yolo-pose-fall-detection/) | Pose estimation, tracking, torso angle, bounding-box ratio, temporal confirmation | Pose-based fall detection |
| [YOLOv5 and MediaPipe Body Part Detection](yolov5-mediapipe-body-part-detection/) | Object detection, 33 pose landmarks, anatomical region estimation | Combined object and human body analysis |
| [MediaPipe Face Landmark Detection](mediapipe-face-landmark-detection/) | Face Landmarker Tasks API, 478 landmarks, facial mesh, iris visualization | Multi-face landmark analysis |
| [YOLO License Plate Recognition](yolo-license-plate-recognition/) | Specialized YOLO detector, FastPlateOCR, ONNX Runtime, cumulative recognition confirmation | Automatic license plate recognition |

## Technical Learning Roadmap

### 1. Object Detection

- Pretrained object detection models
- Bounding-box coordinates and class predictions
- Detection confidence thresholds
- Input resolution and inference configuration
- Prediction visualization

### 2. Human Pose and Landmark Estimation

- Human anatomical keypoints
- Landmark confidence, visibility, and presence
- Normalized and pixel-space coordinates
- Skeleton connections
- Facial mesh and contour visualization
- Multi-person and multi-face inference

### 3. Multi-Model Integration

- Independent object detection and pose estimation
- Sequential detection and recognition pipelines
- Region-of-interest extraction
- Optical character recognition
- Prediction normalization
- Anatomical region estimation from landmarks

### 4. Temporal Analysis and Decision Logic

- Video frame processing
- Timestamp-aware inference
- Object tracking and track-specific state
- Geometric posture estimation
- Temporal confirmation and recovery thresholds
- Cumulative OCR recognition confirmation

### 5. Inference Engineering and Performance

- CPU, CUDA, and MPS device selection where supported
- ONNX Runtime execution providers
- Input resolution and inference latency
- CPU versus MPS performance benchmarking
- Configurable inference parameters
- Headless execution
- Annotated video export

## General Inference Workflow

```mermaid
flowchart TD
    A[Image or Video Input] --> B[Input Preprocessing]
    B --> C[Pretrained Model Inference]
    C --> D[Prediction Extraction]
    D --> E[Confidence Filtering]
    E --> F[Application-Specific Processing]
    F --> G[Visualization]
    G --> H[Display or Export]
```

The exact inference pipeline varies depending on the application and model architecture.

## Multi-Model Inference Examples

### YOLOv5 and MediaPipe Body Part Detection

```mermaid
flowchart TD
    A[Input Frame] --> B[YOLOv5 Object Detection]
    A --> C[MediaPipe Pose Landmarker]
    B --> D[Object Bounding Boxes]
    C --> E[Anatomical Landmarks]
    E --> F[Estimated Body Regions]
    D --> G[Combined Visualization]
    F --> G
```

YOLOv5 and MediaPipe process the same input independently. Body-region labels are derived from landmark coordinates rather than a separately trained body-part detection model.

### YOLO License Plate Recognition

```mermaid
flowchart TD
    A[Input Frame] --> B[YOLO Plate Detection]
    B --> C[License Plate Cropping]
    C --> D[FastPlateOCR]
    D --> E[Text Normalization]
    E --> F[Recognition Confirmation]
    F --> G[Annotated Output]
```

This application uses a sequential detection-and-recognition pipeline. Cumulative recognition confirmation is a heuristic rather than persistent vehicle tracking.

## Experimentation and Documentation

Individual applications include relevant combinations of:

- Configurable command-line interfaces
- Reproducible execution commands
- Pretrained model setup instructions
- Annotated image outputs
- Video and GIF demonstrations
- Confidence threshold configuration
- Technical implementation explanations
- Qualitative prediction analysis
- Inference performance benchmarking
- Implementation limitations

The YOLOv8 pose estimation application additionally includes CPU and MPS inference benchmarking and video-based keypoint analysis.

Refer to each application's README for its specific implementation, experiments, dependencies, and results.

## Environment

The applications primarily use:

| Technology | Purpose |
|---|---|
| Python | Application development |
| OpenCV | Image and video processing |
| PyTorch | Deep learning inference |
| YOLOv5 / Ultralytics YOLO | Object detection and pose estimation |
| MediaPipe | Human pose and facial landmark estimation |
| FastPlateOCR | License plate character recognition |
| ONNX Runtime | OCR inference |
| NumPy | Numerical and geometric processing |
| FFmpeg | Video conversion and GIF generation |

### Hardware Acceleration

Selected applications support configurable inference devices:

- CPU
- Apple Silicon MPS
- NVIDIA CUDA

OCR execution providers are managed separately through ONNX Runtime. MediaPipe inference is also independent of the PyTorch device configuration.

Hardware acceleration availability depends on the application, model, operating system, and installed dependencies.

### Installation

Install dependencies from the corresponding application directory:

```bash
pip install -r requirements.txt
```

Some applications require additional pretrained model files. Follow the model setup instructions in each application's README.

## Runtime Verification

The applications were locally tested on macOS with Apple Silicon and Python 3.11.

Runtime verification includes application-specific combinations of pretrained model inference, annotated output generation, video processing, and visual demonstrations.

Cross-platform compatibility and production-level performance have not been comprehensively validated.

## Scope and Limitations

This collection focuses on pretrained model inference and computer vision application engineering.

No additional model training or fine-tuning was performed within these applications.

Selected experiments investigate inference performance and qualitative prediction behavior rather than establishing comprehensive model accuracy.

Prediction quality may depend on:

- Input resolution and image quality
- Lighting and camera orientation
- Subject visibility and occlusion
- Model architecture and training distribution
- Confidence thresholds
- Hardware and inference runtime

The applications are intended for technical learning, experimentation, and reproducible demonstrations rather than production deployment.

## Related Work

- [Classical Computer Vision with OpenCV](../opencv/)
- [Computer Vision Overview](../)

Dedicated deep learning training, model optimization, and machine learning engineering experiments are maintained separately.

## Licensing

Third-party models, dependencies, and demonstration media are subject to their respective upstream licenses.

Use authorized input media and respect applicable privacy and redistribution requirements.