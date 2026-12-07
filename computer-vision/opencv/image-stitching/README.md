# Image Stitching

Classical OpenCV coursework extended from the original three-image stitching exercise. Reconstruct overlapping views using OpenCV Stitcher; no neural network training is involved.

## Demonstrations

![Three-image panorama](screenshots/three.png)

## What each experiment is trying to teach you

| Experiment | Learning objective and what to observe | Conceptual guide |
|---|---|---|
| A — Two images | Establish a baseline: shared features allow two views to form a wider scene. | ![](diagrams/two.svg) |
| B — Three images | Reconstruct a wider scene; compare coverage with A. | ![](diagrams/three.svg) |
| C — Resolution | Height normalization preserves aspect ratios but resampling can change features and coverage. Compare output dimensions with B. | ![](diagrams/resolution.svg) |
| D — Exposure | Inspect brightness transitions in overlapping regions; compensation is not guaranteed to remove every seam. | ![](diagrams/exposure.svg) |
| E — Failure | A textureless, unrelated input cannot supply reliable correspondences. A failure is the expected result. | ![](diagrams/failure.svg) |
| F — Planar | Use SCANS mode for overlapping crops of a flat illustrated surface. | ![](diagrams/planar.svg) |

The diagrams are conceptual, not measured results.

## Installation

```bash
pip install -r requirements.txt
```

## Usage and reproduction

Run from this directory. Press any key to close the preview. Add `--no-display` for headless use. `--output` saves the full stitched image; `--output-image` saves the labeled comparison panel. A failed stitch returns exit code 1 and does not write a panorama (an existing output file is not deleted).

```bash
python image_stitching.py -f1 assets/landscape/left.png -f2 assets/landscape/center.png -f3 assets/landscape/right.png
```

The following commands reproduce all six screenshots and output files. Explicit ordering keeps the left-to-right input sequence clear.

```bash
python image_stitching.py --images assets/landscape/{left,center}.png --no-display --output outputs/two.png --output-image screenshots/two.png

python image_stitching.py --images assets/landscape/{center,left,right}.png --no-display --output outputs/three.png --output-image screenshots/three.png

python image_stitching.py --images assets/different_resolution/{center,left,right}.png --no-display --output outputs/resolution.png --output-image screenshots/resolution.png

python image_stitching.py --images assets/exposure/{center,left,right}.png --no-display --output outputs/exposure.png --output-image screenshots/exposure.png

python image_stitching.py --images assets/insufficient_overlap/{left,right}.png --no-display --output outputs/failure.png --output-image screenshots/failure.png

python image_stitching.py --images assets/planar/{center,left,right}.png --mode scans --no-display --output outputs/planar.png --output-image screenshots/planar.png
```

The failure command intentionally returns a nonzero exit code. Use `--no-normalize` to compare native input resolutions. Default normalization uses the first image height, so input order matters.

## Algorithm

```mermaid
flowchart TD
 A[Load overlapping images] --> B[Optional height normalization]
 B --> C[OpenCV Stitcher: PANORAMA or SCANS]
 C --> D{Success?}
 D -->|Yes| E[Save full output and preview]
 D -->|No| F[Report status and diagnostic preview]
```

Internally, Stitcher estimates image correspondences, camera or affine transformations, warps images into a shared coordinate system and blends overlapping content. PANORAMA is intended for photographic panoramas, while SCANS uses an affine-oriented pipeline for flat surfaces. This application delegates these stages to OpenCV rather than implementing SIFT or RANSAC manually. Exposure compensation and seam estimation depend on the selected pipeline. Parallax, moving subjects, repetitive textures and weak overlap can produce artifacts or failures.

## Actual execution results

| Experiment | Status | Output size (width × height) | Preview |
|---|---|---|---|
| A | OK | 1148 × 480 | [View](screenshots/two.png) |
| B | OK | 1498 × 480 | [View](screenshots/three.png) |
| C | OK | 1123 × 359 | [View](screenshots/resolution.png) |
| D | OK | 1498 × 480 | [View](screenshots/exposure.png) |
| E | NEED_MORE_IMGS | None | [View](screenshots/failure.png) |
| F | OK | 1500 × 480 | [View](screenshots/planar.png) |

## Reproducibility and limitations

`python generate_demo.py` recreates the synthetic illustrated landscape and planar pattern crops using a fixed random seed. These are original programmatic fixtures, not photographs or the original classroom mountain and wind turbine assets. They test controlled overlap, scale and exposure, not real camera rotation, lens distortion or parallax. The failure fixture combines absent overlap with absent texture, so it does not isolate overlap alone. Results were executed headlessly on Linux with OpenCV 4.13.0; macOS GUI validation is pending. Dimensions can vary with OpenCV version and input order. Success status is not a quantitative image-quality metric.
