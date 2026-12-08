# OpenCV — Classical Computer Vision

A collection of classical computer vision applications developed and extended from AI coursework, focusing on image processing, segmentation, feature extraction, geometric estimation, and video analysis using OpenCV and Python.

Each application explores a specific computer vision problem through reproducible experiments, configurable processing parameters, visual demonstrations, and technical explanations.

## Applications

| Application | Core Techniques | Application Scenario |
|---|---|---|
| [Image Processing](image-processing/) | Resizing, Gaussian filtering, median filtering, geometric transformation | Image preprocessing and enhancement |
| [Foreground Segmentation](foreground-segmentation/) | GrabCut, foreground extraction, mask generation | Object isolation and background removal |
| [QR and Barcode Detection](qr-barcode-detection/) | OpenCV, Pyzbar, ZBar, geometric localization | Automated code recognition |
| [Motion Detection](motion-detection/) | MOG2, background subtraction, morphological operations, contour extraction | Video motion analysis |
| [Color Detection](color-detection/) | HSV thresholding, color segmentation, interactive parameter adjustment | Color-based object and industrial indicator detection |
| [Image Comparison](image-comparison/) | SIFT, feature matching, RANSAC, image registration, SSIM, absolute difference | PCB visual inspection and defect localization |
| [Image Stitching](image-stitching/) | Feature matching, geometric alignment, panorama and scan stitching | Multi-image reconstruction |
| [Lane Detection](lane-detection/) | HLS, HSV, Canny, ROI, Hough transform, line fitting, temporal smoothing | Road lane boundary estimation |
| [Vanishing Point Detection](vanishing-point-detection/) | Canny, morphological closing, Hough transform, line intersections, robust aggregation | Perspective and geometric estimation |

## Technical Learning Roadmap

The applications cover several fundamental areas of classical computer vision:

### 1. Image Processing and Segmentation

- Image resizing and geometric transformations
- Noise reduction and spatial filtering
- Color-space transformations
- Foreground and background separation
- Binary masks and morphological operations

### 2. Feature Extraction and Recognition

- Contour detection and geometric localization
- QR code and barcode recognition
- SIFT feature extraction and matching
- Edge detection and Hough line extraction

### 3. Image Registration and Reconstruction

- Feature-based image alignment
- RANSAC-based geometric estimation
- Structural similarity and pixel-level comparison
- Difference masks and candidate defect localization
- Panorama and scan reconstruction

### 4. Video Analysis and Geometric Estimation

- Background modeling and motion detection
- Region-of-interest selection
- Lane boundary estimation
- Line-intersection aggregation
- Mean versus median estimation
- Temporal smoothing and frame-to-frame stability

## General Processing Workflow

```mermaid
flowchart TD
    A[Image or Video Input] --> B[Preprocessing]
    B --> C[Segmentation or Feature Extraction]
    C --> D[Geometric or Statistical Analysis]
    D --> E[Detection or Estimation]
    E --> F[Visualization and Export]
    F --> G[Experiment Evaluation]
```

The exact processing pipeline varies depending on the application.

## Experimentation and Documentation

Individual applications include relevant combinations of:

- Configurable command-line interfaces
- Reproducible execution commands
- Controlled synthetic experiments and example media
- Intermediate processing visualizations
- Actual execution screenshots
- Video and GIF demonstrations
- Illustrated algorithm explanations
- Parameter sensitivity and method comparisons
- Failure cases and implementation limitations

Refer to each application's README for its specific implementation, dependencies, experiments, and results.

## Environment

The applications primarily use:

- Python
- OpenCV
- NumPy

Additional dependencies, such as Scikit-image and Pyzbar, are documented in the corresponding application directories.

Install dependencies using the application's `requirements.txt`:

```bash
pip install -r requirements.txt
```

Run commands from the corresponding application directory.

## Scope and Limitations

This collection focuses on classical, algorithm-based computer vision rather than neural network training or pretrained deep learning inference.

The implementations are intended for technical learning, experimentation, and reproducible demonstrations. They are not production-validated industrial inspection, surveillance, or autonomous driving systems.

Detection and estimation performance may depend on image quality, lighting, camera position, parameter selection, and scene characteristics.

## Related Work

- [Deep Learning Inference](../deep-learning-inference/)
- [Computer Vision Overview](../)

Pretrained deep learning inference and model-training experiments are organized separately to distinguish classical computer vision techniques from neural network inference and machine learning engineering workflows.