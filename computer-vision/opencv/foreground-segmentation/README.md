# Interactive Foreground Segmentation with GrabCut

A classical computer vision coursework project using OpenCV to extract foreground objects from images through interactive region-of-interest (ROI) selection. No pretrained neural network is required.

## Features

- Interactive rectangular ROI selection and retry
- Configurable GrabCut iterations
- Morphological opening and closing for mask refinement
- External contour extraction and polygon approximation
- Export of annotated images, binary masks and foreground images

## How it works

```mermaid
flowchart TD
    A[Input image] --> B[Select rectangular ROI]
    B --> C[Initialize foreground and background labels]
    C --> D[Estimate Gaussian mixture models]
    D --> E[Graph-cut energy minimization]
    E --> F{Iterations complete?}
    F -->|No| D
    F -->|Yes| G[Binary foreground mask]
    G --> H[Morphological opening and closing]
    H --> I[Extract external contours and approximate polygons]
    H --> J[Apply mask to original image]
    I --> K[Annotated image]
    J --> L[Extracted foreground]
```

GrabCut models foreground and background color distributions using Gaussian mixture models (GMMs). Graph-cut optimization balances pixel color likelihood with spatial consistency. Pixels outside the initial rectangle are definite background; pixels inside are initially probable foreground. The models and labels are refined iteratively.

The implementation converts definite and probable foreground labels into a binary mask (255 = foreground, 0 = background), applies a 5 × 5 morphological opening followed by closing with two iterations, and approximates external contours. The exported foreground PNG uses the refined mask as its alpha channel.

### Visual learning guide: GrabCut in four stages

The following schematic illustrations explain the algorithm; they are not measured execution results.

#### 1. ROI initialization

![ROI initialization](diagrams/01-roi.svg)

Pixels outside the rectangle are definite background. Pixels inside are initially probable foreground, not guaranteed object pixels. Include the entire object and leave some background outside the rectangle.

#### 2. Gaussian mixture models (GMMs)

![Foreground and background color models](diagrams/02-gmm.svg)

Separate GMMs estimate foreground and background color distributions. Each mixture combines multiple Gaussian components, allowing an object to contain several colors. The illustrated color samples are conceptual, not fitted probability distributions.

#### 3. Graph-cut optimization

![Pixel graph and conceptual cut](diagrams/03-graph-cut.svg)

Pixels form graph nodes with connections to neighboring pixels and foreground/background terminals. Energy minimization balances color likelihood (data cost) against neighboring-label consistency (smoothness cost). Strong color boundaries make label changes less costly. The GMM estimation and graph-cut stages repeat iteratively to refine the labels.

#### 4. Generate segmentation outputs

![Binary mask and extracted foreground](diagrams/04-outputs.svg)

Definite and probable foreground labels become white (255); background becomes black (0). The implementation refines the mask with morphological operations, then applies it as an alpha channel to extract the foreground. External contours are separately approximated for visualization; they need not match every mask pixel or preserve internal holes.

**Review takeaway:** GrabCut uses color and spatial consistency, not semantic object recognition. A bicycle can retain background inside its frame even when the apple is segmented well. More iterations alone may not fix incorrect foreground/background assignments.

## Installation

Run from this application directory in a Python environment with GUI support:

```bash
pip install -r requirements.txt
```

## Usage

```bash
python grabcut_segmentation.py -f assets/simple_foreground.png --iterations 5 --prefix simple
python grabcut_segmentation.py -f assets/complex_foreground.png --iterations 5 --prefix complex
```

Draw a rectangle around the object, leaving background outside it. Press Enter or Space to confirm.

| Control | Action |
| --- | --- |
| S | Save all three outputs |
| R | Select a new ROI |
| Q / Esc | Quit |

Use `--output-dir` to change the default `screenshots/` output directory. The default iteration count is five.

## Demonstration results

The following results were generated during local interactive testing using original synthetic demonstration assets.

### Test A — Simple foreground

![Apple input](assets/simple_foreground.png)

| ROI and contour | Binary mask | Extracted foreground |
| --- | --- | --- |
| ![Apple contour](screenshots/simple_contour.png) | ![Apple mask](screenshots/simple_mask.png) | ![Apple foreground](screenshots/simple_foreground.png) |

The apple body, stem and leaf are largely preserved, with most background and shadow removed. Minor boundary artifacts remain. The polygon is coarser than the mask because of contour approximation.

### Test B — Complex foreground

![Bicycle input](assets/complex_foreground.png)

| ROI and contour | Binary mask | Extracted foreground |
| --- | --- | --- |
| ![Bicycle contour](screenshots/complex_contour.png) | ![Bicycle mask](screenshots/complex_mask.png) | ![Bicycle foreground](screenshots/complex_foreground.png) |

Most bicycle structures are retained, but substantial background regions inside and around the frame are incorrectly classified as foreground. Thin structures and internal gaps make the task more difficult.

## Limitations and lessons learned

- GrabCut depends on ROI initialization, color distributions and spatial consistency rather than semantic object recognition.
- Morphological operations can remove thin foreground details or fill small background gaps.
- External polygon contours do not represent internal holes and are not identical to pixel-level masks.
- More iterations do not guarantee improved segmentation. Foreground/background scribbles could improve initialization in a future version.
- Results are qualitative; no ground-truth masks or numerical accuracy, IoU or Dice scores were evaluated.

## Environment and assets

Tested interactively on macOS. Windows and Linux compatibility has not been verified. The included synthetic apple and bicycle images replace the original third-party classroom photograph. The demonstration is local; no hosted service or Codespaces environment is required.
