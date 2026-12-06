# OpenCV — Image Processing

A collection of foundational computer vision exercises covering image resizing, Gaussian smoothing and interactive perspective rectification using Python and OpenCV. These are classical image-processing operations, not model-training applications.

## Setup

Use a Python environment with GUI support for the interactive perspective example.

```bash
pip install -r requirements.txt
mkdir -p screenshots
```

Run all commands from this project directory. Tested on macOS; Windows and Linux GUI behavior has not been verified.

## 1. Image Scaling

Resize an image to a specified width and height using `cv2.resize()`. The script uses OpenCV's default bilinear interpolation (`INTER_LINEAR`), which estimates output pixel values from neighboring input pixels.

![Image scaling concept](diagrams/image_scaling.png)

Horizontal and vertical scale factors are `target_width / original_width` and `target_height / original_height`. If these differ, object proportions change. The script does not add padding or preserve aspect ratio automatically.

```bash
python image_scaling.py -f assets/scaling_test.png -c 640 480
mv output.jpg screenshots/resized_640x480.jpg
```

| Argument | Description |
| --- | --- |
| `-f` | Input image path |
| `-c W H` | Target width and height in pixels |

| Input | Resized output (640 × 480) |
| --- | --- |
| ![Input](assets/scaling_test.png) | ![Resized](screenshots/resized_640x480.jpg) |

## 2. Gaussian Smoothing

Apply a weighted neighborhood average using `cv2.GaussianBlur()`. Pixels near the kernel center receive greater weight. The Gaussian standard deviation (sigma) controls how broadly the weights are distributed.

![Gaussian kernel weights](diagrams/gaussian_smoothing.png)

The diagram shows normalized one-dimensional kernels; the two-dimensional Gaussian filter is separable into horizontal and vertical operations.

```bash
python gaussian_smoothing.py -f assets/noise_test.png --ksize 5 --sigma 1.5
mv output.jpg screenshots/gaussian_smoothed.jpg
python gaussian_smoothing.py -f assets/noise_test.png --ksize 11 --sigma 3
mv output.jpg screenshots/gaussian_smoothed_strong.jpg
```

| Argument | Description |
| --- | --- |
| `-f` | Input image path |
| `--ksize` | Square kernel size; positive odd integer (default 5). The script increments even values by one. |
| `--sigma` | Gaussian standard deviation in pixels (default 1.5) |

| Noisy input | Moderate smoothing | Strong smoothing |
| --- | --- | --- |
| ![Noisy input](assets/noise_test.png) | ![Moderate](screenshots/gaussian_smoothed.jpg) | ![Strong](screenshots/gaussian_smoothed_strong.jpg) |

The stronger configuration visibly suppresses noise but also softens text, grid lines and object boundaries. Kernel size determines the neighborhood extent; sigma controls the weight distribution within it. Both parameters change in this demonstration, so their individual effects are not isolated.

## 3. Perspective Transformation

Rectify a planar quadrilateral into a front-facing rectangular image using a 3 × 3 homography matrix. Four corresponding source and destination points determine the mapping (for nondegenerate configurations).

![Perspective transformation concept](diagrams/perspective_transform.png)

The script resizes the input to a display width of 800 pixels, orders the selected corners, estimates output dimensions from opposite edge lengths, computes the matrix with `cv2.getPerspectiveTransform()` and applies it with `cv2.warpPerspective()`.

```bash
python perspective_transform.py -f assets/perspective_test.png
```

Click the four outer corners in clockwise order starting at the top left. Press `r` to reset or another key to exit. The script automatically saves the selected points and rectified output.

| Distorted input | Selected corners | Rectified output |
| --- | --- | --- |
| ![Input](assets/perspective_test.png) | ![Selected](screenshots/perspective_selected.png) | ![Rectified](screenshots/perspective_rectified.png) |

The grid and card boundaries become approximately horizontal and vertical. The destination dimensions are estimated from projected edge lengths, so the original physical aspect ratio is not guaranteed. A known target aspect ratio could improve geometric accuracy. The point-ordering heuristic also assumes a roughly upright quadrilateral.

## Project Structure

```text
image-processing/
├── assets/           # Synthetic input images
├── diagrams/         # Educational illustrations
├── screenshots/      # Actual execution results
├── image_scaling.py
├── gaussian_smoothing.py
├── perspective_transform.py
├── requirements.txt
└── README.md
```

## Notes

- Scaling and smoothing write `output.jpg` in the working directory; rename or move it before the next run.
- Input assets and conceptual diagrams were created for these exercises rather than using third-party photographs.
- Results are qualitative demonstrations, not quantitative benchmarks.
- These exercises are adapted from AI coursework and organized for reproducible learning.
