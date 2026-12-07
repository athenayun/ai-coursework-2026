# Image Comparison — PCB Visual Defect Inspection

A classical computer vision coursework application for reference-based automated optical inspection (AOI). It aligns an inspection image to a reference using SIFT, FLANN and RANSAC, then localizes candidate differences using SSIM or an absolute-difference baseline. No model training is involved.

## Demonstration

All inputs are original, deterministic synthetic PCB-like fixtures, not photographs of actual circuit boards.

![Combined defects and misalignment](screenshots/combined.png)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python image_comparison.py -f1 assets/pcb_reference.png -f2 assets/pcb_missing_component.png
```

Press any key in the visualization window to close it. Use `--no-align` for already registered images of equal dimensions. Use `--method absdiff` to compare the grayscale absolute-difference baseline. `-o`, `--output` and `--output-image` are equivalent and save the result panel without opening a window.

| Argument | Meaning | Default |
|---|---|---|
| `--ssim-threshold` | Local SSIM below this value is a difference | 0.57 |
| `--abs-threshold` | Absolute intensity difference above this value | 25 |
| `--min-area` | Minimum connected-component pixel area | 16 |
| `--min-extent` | Minimum component area / bounding box area | 0.1 |
| `--no-align` | Skip feature alignment | Off |
| `--method` | ssim or absdiff | ssim |
| `--detailed` | Show the eight diagnostic panels | Off |
| `--no-display` | Suppress GUI | Off |

## Reproduce the experiments

Run from this directory. The generator recreates the seven input images; the commands below recreate the eight primary result panels and one detailed view.

```bash
python generate_demo.py
for pair in identical:identical missing_component:missing_component surface_defects:surface_defects misaligned:alignment illumination:illumination combined:combined; do
    python image_comparison.py -f1 assets/pcb_reference.png -f2 "assets/pcb_${pair%:*}.png" --no-display --output-image "screenshots/${pair#*:}.png"
done
python image_comparison.py -f1 assets/pcb_reference.png -f2 assets/pcb_misaligned.png --no-align -o screenshots/no_alignment.png
python image_comparison.py -f1 assets/pcb_reference.png -f2 assets/pcb_missing_component.png --method absdiff -o screenshots/absdiff.png
```

## What each experiment is trying to teach you

| Test | Learning objective | What to look for | Visual guide |
|---|---|---|---|
| B — Identical | Establish a negative control | No candidate regions; dark difference map. | ![defect localization](diagrams/defect-localization.svg) |
| C — Missing component | Localize a missing part | Compare the numbered crop of the reference component with the empty inspection location. | ![defect localization](diagrams/defect-localization.svg) |
| D — Surface defects | Localize two distinct changes | A scratch and a damaged chip edge; inspect both crop pairs. | ![defect localization](diagrams/defect-localization.svg) |
| E — Alignment | Correct camera pose changes | Rotated input becomes registered; no candidate regions. Use detailed mode to see the raw input and overlap. | ![image registration](diagrams/image-registration.svg) |
| F — No alignment | Understand false detections from pose | Same defect-free input as E, but many regions appear because corresponding pixels do not line up. | ![image registration](diagrams/image-registration.svg) |
| G — Illumination | Test one moderate brightness change | Inspection is darker, but no regions exceed the configured detection filters. This does not establish general lighting invariance. | ![illumination robustness](diagrams/illumination-robustness.svg) |
| H — Combined | Separate defects from pose changes | Missing component, scratch and chip damage remain after registration. | ![complete pipeline](diagrams/complete-pipeline.svg) |
| I — Absolute difference | Compare pixel and structural differences | Same input as C; two disconnected regions rather than one. Counts depend on thresholds and morphology. | ![algorithm comparison](diagrams/algorithm-comparison.svg) |

The small diagrams are conceptual illustrations, not measured execution outputs. See Results for the actual screenshots.

### Reading the visualization

The default four-panel view shows reference, inspection in reference coordinates, a fixed-scale difference heatmap and numbered candidate boxes on the inspection. Dark means little difference, brighter means larger difference; gray indicates invalid overlap. SSIM heat intensity represents `(1 - SSIM) / 2`, while absolute difference uses intensity differences divided by 255. These scales are not equivalent metrics. Up to three candidate crop pairs are shown below, in connected-component order, not ranked by severity. No crops are shown if no regions survive filtering. The heatmap shows differences before thresholding; boxes show only retained regions.

Use `--detailed` to inspect all eight processing stages, including raw input, valid overlap, binary mask and a sample of at most 30 inlier matches (the displayed count still includes all inliers).

```bash
python image_comparison.py -f1 assets/pcb_reference.png -f2 assets/pcb_combined.png --detailed -o screenshots/detailed.png
```

![Detailed diagnostic view](screenshots/detailed.png)

## Results

| Experiment | Mean SSIM | Candidate regions |
|---|---:|---:|
| Identical | 1.0000 | 0 |
| Missing component | 0.9909 | 1 |
| Surface marks | 0.9924 | 2 |
| Rotation and translation, aligned | 0.9959 | 0 |
| Illumination variation | 0.9876 | 0 |
| Combined defects and misalignment | 0.9777 | 3 |
| Rotation and translation, no alignment | 0.6192 | 12 |
| Absolute difference, missing component | N/A | 2 |

| Experiment | Execution output |
|---|---|
| Identical | ![Identical](screenshots/identical.png) |
| Missing component | ![Missing component](screenshots/missing_component.png) |
| Surface marks | ![Surface marks](screenshots/surface_defects.png) |
| Alignment | ![Alignment](screenshots/alignment.png) |
| Illumination | ![Illumination](screenshots/illumination.png) |
| No alignment | ![No alignment](screenshots/no_alignment.png) |
| Absolute difference | ![Absolute difference](screenshots/absdiff.png) |

The missing component produces two disconnected regions with the absolute-difference baseline and one with SSIM under these thresholds. Region counts are not physical defect counts. The combined result is shown at the top.

## Algorithm and learning notes

```mermaid
flowchart TD
    A[Reference and inspection images] --> B[SIFT keypoints and descriptors]
    B --> C[FLANN nearest neighbors and Lowe ratio test]
    C --> D[RANSAC homography]
    D --> E[Warp inspection and create valid overlap mask]
    A -->|Optional no-align| E
    E --> F[Grayscale and Gaussian blur]
    F --> G[Local SSIM or absolute difference]
    G --> H[Threshold and mask invalid pixels]
    H --> I[Dilation and morphological closing]
    I --> J[Connected components]
    J --> K[Area and extent filtering]
    K --> L[Bounding boxes on aligned inspection]
```

### Feature alignment

SIFT describes distinctive local structures using gradient information and is designed to tolerate scale and rotation changes. FLANN retrieves approximate nearest descriptor neighbors. Lowe's ratio test accepts a match when the nearest distance is less than 0.7 times the second nearest. RANSAC estimates a homography using consistent matches while rejecting outliers. The homography maps inspection coordinates into reference coordinates. A warped white mask identifies valid overlap; erosion reduces boundary artifacts. Failed alignment stops the program rather than silently comparing unrelated coordinates.

![Alignment and comparison](diagrams/alignment.svg)

### SSIM versus absolute difference

SSIM compares local luminance, contrast and structure. Its local values can range from -1 to 1; 1 represents identical local content. The reported mean averages the local map over valid pixels. A high global score can hide a small localized defect, so thresholding the local map is essential. The original classroom code maps SSIM to 0–255 via `(SSIM + 1) * 127.5` and thresholds at 200; the new direct cutoff of 0.57 approximates that behavior without quantization. Absolute difference instead measures the magnitude of grayscale intensity changes. Both methods use Gaussian smoothing before comparison.

### Connected components and extent

Dilation expands foreground regions; closing fills small gaps. Connected components group neighboring foreground pixels. Extent is component pixel area divided by bounding-box area. Sparse regions may be rejected, but thin real defects can also be lost. The original upper area filter (half the image area) is retained; this can suppress large genuine changes.

![Extent filtering](diagrams/extent.svg)

## Validation and limitations

Eight revised headless experiments and the detailed view were executed on Linux with OpenCV 4.13.0 and scikit-image 0.26.0. The earlier version was validated on macOS with matching region counts; the revised GUI remains to be tested locally. The fixtures are deterministic illustrations, not a labeled industrial dataset. Results are qualitative; no precision, recall or production reliability is claimed. Homography assumes approximately planar geometry; repeated patterns, insufficient texture, severe perspective changes, lighting, shadows and resampling can cause errors. Grayscale comparison may miss changes with similar luminance. Thresholds and morphology can merge or split defects. Non-overlapping regions are excluded and cannot be inspected. The illumination experiment tests only one global intensity transformation. The alignment comparison uses different valid regions, so its mean scores are not strictly paired over identical pixels. The two surface marks are stylized edits, not physically simulated broken circuitry.

## Classroom reference

Original exercise: `python compare.py -f1 pcb1.jpg -f2 pcb2.jpg` (November 16 OpenCV coursework). The original SIFT/FLANN/RANSAC, SSIM, morphology and connected-component pipeline is retained, with configurable thresholds, error handling, optional alignment, an absolute-difference baseline and reproducible exports added. Original PCB photos were not supplied.
