# Vanishing Point Detection

A classical OpenCV coursework application for estimating perspective convergence in road images and videos. Consolidates `vanish.py`, `vanish_fixed.py` and `vanish_video.py` while retaining their median-intersection baseline.

![Video demonstration](demos/vanishing_point_result.gif)

[Annotated video](demos/vanishing_point_result.mp4) · [Unsmoothed comparison](demos/unsmoothed.mp4)

## Processing stages

| Stage | Implementation |
|---|---|
| Preprocessing | Grayscale, Gaussian blur (5 × 5, sigma 1.5) |
| Edge detection | Canny (50, 150) |
| Connect fragmented edges | Morphological closing (3 × 3) |
| Road selection | Optional normalized rectangular ROI |
| Line extraction | Probabilistic Hough transform |
| Candidate filtering | Optional absolute angle range and opposite-slope pairing |
| Perspective estimation | Pairwise infinite-line intersections, coordinate-wise median or mean |
| Video stability | Exponential temporal smoothing |

## What each experiment is trying to teach you

| Illustration | Learning objective |
|---|---|
| <img src="diagrams/input.svg" width="150"> | **Input analysis (A):** Understand why dashboard, mirror and roadside edges can distract a full-image estimator. |
| <img src="diagrams/edges.svg" width="150"> | **Edge detection (A):** Canny identifies intensity boundaries, not semantic lane markings. |
| <img src="diagrams/closing.svg" width="150"> | **Closing and ROI (B):** Connect small gaps and restrict the search to the visible road. |
| <img src="diagrams/hough.svg" width="150"> | **Line extraction and filtering (C):** Reject near-horizontal and near-vertical candidates; optionally pair opposite slopes. |
| <img src="diagrams/intersections.svg" width="150"> | **Intersection aggregation (D/E):** Compare mean and median and inspect scattered intersection candidates. |
| <img src="diagrams/estimate.svg" width="150"> | **Video and failure cases (F–I):** Estimate convergence frame by frame, compare smoothing, reject insufficient evidence and export results. |

Illustrations are conceptual, not measured outputs.

## Mathematical foundations

A vanishing point is the image projection of a direction shared by parallel 3D lines. Different directions may have different vanishing points.

For lines $a_1x+b_1y+c_1=0$ and $a_2x+b_2y+c_2=0$:

$$D=a_1b_2-a_2b_1$$

$$x=\frac{b_1c_2-b_2c_1}{D},\qquad y=\frac{c_1a_2-c_2a_1}{D}$$

Parallel or coincident lines have no unique finite intersection. The implementation uses the equivalent vector cross-product formulation. Nearly parallel lines can yield distant intersections; the classroom bounds of −2 to 3 image widths/heights are retained.

The coordinate-wise median is less sensitive to extreme intersections than the mean, but neither guarantees the correct perspective direction. For example, x coordinates 100, 102, 104, 110, 500 have median 104 and mean 183.2.

### Temporal smoothing

$$V_t=\alpha\hat V_t+(1-\alpha)V_{t-1}$$

Here $\hat V_t$ is the raw point, $V_{t-1}$ the previous smoothed point and $V_t$ the new point. The calculation is applied to both coordinates. For previous x=50 and raw x=56, alpha 0.25 yields 51.5.

| Alpha | Behavior |
|---:|---|
| 0.10 | Strong smoothing, slower response |
| 0.25 | Default |
| 0.50 | More responsive |
| 1.00 | No smoothing |

Missing estimates reset smoothing. Excessive smoothing introduces lag and cannot correct a systematically wrong estimate.

## Setup

```bash
pip install -r requirements.txt
```

Run commands from this application directory. The video is shared with the neighboring lane detection application to avoid duplication. Press q or Esc to stop video playback.

## Reproducible experiments

### A — Classroom baseline

```bash
python vanishing_point.py -f assets/driving.webp --detailed
```

![Baseline](screenshots/baseline.png)

### B — Road ROI

```bash
python vanishing_point.py -f assets/driving.webp --roi .28 .46 .88 .60 --min-length 20 --hough 20 --detailed
```

The road occupies a narrow strip in this photograph, so Hough threshold and minimum length are also reduced. This is a combined parameter change, not an isolated ROI ablation.

![ROI](screenshots/roi.png)

### C/E — Angle filtering and intersection visualization

```bash
python vanishing_point.py -f assets/driving.webp --roi .28 .46 .88 .60 --min-length 20 --hough 20 --angle 10 80 --opposite --detailed
```

![Filtered](screenshots/filtered.png)

Green segments are accepted Hough lines; yellow dots are visible intersections; the red dot is the estimated point. Off-image intersections may contribute to aggregation but are not drawn.

### D — Mean instead of median

```bash
python vanishing_point.py -f assets/driving.webp --roi .28 .46 .88 .60 --min-length 20 --hough 20 --angle 10 80 --opposite --aggregate mean --detailed
```

![Mean](screenshots/mean.png)

| Experiment | Lines | Intersections | Estimated (x,y), resized pixels |
|---|---:|---:|---|
| A | 94 | 3735 | (347.3, 263.8) |
| B | 65 | 2022 | (397.8, 261.7) |
| C/E | 12 | 20 | (330.7, 273.6) |
| D | 12 | 20 | (350.3, 274.9) |

These are observed execution results, not ground-truth accuracy. Filtering reduces candidate clutter but does not necessarily improve localization. The road convergence appears higher than the filtered estimate in this image.

### F/G — Video and smoothing

```bash
python vanishing_point.py -f ../lane-detection/assets/videolane.mp4 --roi .05 .48 .95 .84 --angle 10 80 --opposite --hough 25 --min-length 25 --min-intersections 3 --width 640
```

Repeat with `--alpha 1` to compare unsmoothed estimates. The supplied videos contain the same first 300 frames. Both runs produced estimates on all 300 frames; availability is not accuracy.

### H — Failure cases

```bash
python vanishing_point.py -f assets/blank.png --detailed
```

![Blank input](screenshots/blank.png)

A synthetic blank image has no usable lines. A deliberately excessive minimum intersection count also demonstrates rejection:

```bash
python vanishing_point.py -f assets/driving.webp --roi .28 .46 .88 .60 --min-length 20 --hough 20 --angle 10 80 --opposite --min-intersections 10000 --detailed
```

![Rejected](screenshots/rejected.png)

### I — Export

```bash
python vanishing_point.py -f ../lane-detection/assets/videolane.mp4 --roi .05 .48 .95 .84 --angle 10 80 --opposite --hough 25 --min-length 25 --min-intersections 3 --width 640 --max-frames 300 --no-display -o demos/vanishing_point_result.mp4

ffmpeg -y -i demos/vanishing_point_result.mp4 -vf 'fps=8,scale=640:-1' -t 8 demos/vanishing_point_result.gif
```

Use `--no-display -o screenshots/example.png` for static image export. FFmpeg is optional for GIF generation only.

## Parameters

| Argument | Default | Purpose |
|---|---|---|
| `--width` | 800 | Processing width |
| `--roi` | None | Normalized x0 y0 x1 y1 |
| `--angle` | None | Absolute angle range in degrees |
| `--opposite` | Off | Pair opposite signed slopes only |
| `--aggregate` | median | Mean or coordinate-wise median |
| `--alpha` | 0.25 | Current estimate weight |
| `--hough` | 60 | Hough vote threshold |
| `--min-length` | 50 | Minimum segment length in pixels |
| `--max-lines` | 150 | Retain longest segments to bound pairwise cost |
| `--min-intersections` | 1 | Minimum retained intersections |
| `--max-frames` | 0 | All frames unless positive limit specified |
| `--detailed` | Off | Six-panel processing view |

## Limitations

The baseline is adapted rather than bit-identical: floating-point intersections, a 150-line cap and optional smoothing are used. Pairwise complexity is quadratic. ROI and angle thresholds are scene-specific; opposite slopes are only a heuristic. Intersections can arise from unrelated structures, curved roads or windshield wipers. A minimum count is not a confidence measure. No labeled ground truth or driving-safety validation is provided. Headless image and video export were tested; macOS GUI validation remains pending.
