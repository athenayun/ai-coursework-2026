# Lane Detection

Classical OpenCV coursework extension of `lane.py` and `lane_fixed.py`. Estimates straight lane boundaries from recorded driving footage without model training.

![Annotated driving demonstration](demos/lane_detection_result.gif)

[Full annotated video](demos/lane_detection_result.mp4)

## Installation

```bash
pip install -r requirements.txt
```

## Usage

Run from this directory. The included classroom clip is resized to 960 × 540; the original 4K file is not needed.

```bash
python lane_detection.py -f assets/videolane.mp4
python lane_detection.py -f assets/videolane.mp4 --detailed
python lane_detection.py -f assets/videolane.mp4 --method canny --detailed
python lane_detection.py -f assets/videolane.mp4 --alpha 1
```

Press Q or Esc to exit. Green shading indicates an ordered pair of estimated boundaries, not a verified safe driving area. A single line may be displayed when only one boundary is available.

## What each experiment is trying to teach you

| Visual guide | Learning objective |
|---|---|
| <img src="diagrams/input.svg" width="160" alt="Input analysis"> | **Input analysis**<br>Understand the effects of road curvature, windshield wipers and camera position. |
| <img src="diagrams/color.svg" width="160" alt="Color filtering vs. Canny"> | **Color filtering vs. Canny**<br>Compare color-based lane selection with intensity-based edge detection. |
| <img src="diagrams/roi.svg" width="160" alt="Region of interest"> | **Region of interest**<br>Reduce irrelevant detections from trees, sky and the vehicle hood. |
| <img src="diagrams/hough.svg" width="160" alt="Hough transform"> | **Hough transform**<br>Extract straight-line candidates from fragmented road markings. |
| <img src="diagrams/fit.svg" width="160" alt="Line fitting and smoothing"> | **Line fitting and smoothing**<br>Consolidate multiple segments and reduce frame-to-frame instability. |
| <img src="diagrams/overlay.svg" width="160" alt="Final overlay and failure cases"> | **Final overlay and failure cases**<br>Understand when the algorithm can and cannot estimate both boundaries. |

Illustrations are conceptual, not execution results. Compare the actual execution examples below to see how these stages behave on real footage.

## Actual execution examples

### Paired estimate — frame 30

![Overlay](screenshots/overlay.png)

### Detailed color pipeline

![Detailed](screenshots/detailed.png)

### Canny alternative

![Canny](screenshots/canny.png)

### Missing pair — frame 150

![Missing pair](screenshots/missing_pair.png)

### Smoothing disabled

![Unsmoothed](screenshots/unsmoothed.png)

Compare moving video rather than a single screenshot to assess flickering.

## Algorithm

```mermaid
flowchart TD
 A[Video frame] --> B[Resize to 960 x 540]
 B --> C[HLS white and HSV yellow masks]
 B --> D[Gaussian blur and Canny]
 C --> E[Opening and ROI]
 D --> E
 E --> F[Probabilistic Hough transform]
 F --> G[Slope and position filtering]
 G --> H[Fit left and right lines]
 H --> I[Temporal smoothing]
 I --> J[Overlay and diagnostics]
```

HLS lightness >= 180 selects white; HSV hue 15–40 and saturation/value >= 70 select yellow. A 3 × 3 morphological opening removes small isolated regions. Canny uses intensity gradients after Gaussian smoothing. The selected mask is restricted to a trapezoid. HoughLinesP returns endpoints; slope sign and projected bottom position separate candidates. Each side requires at least three segments before L2 line fitting. The fitted line is extrapolated to the ROI top and bottom. Smoothing uses `current * alpha + previous * (1-alpha)` and resets a side immediately when its estimate is missing. No stale lane is carried forward.

### Processing stages

| Processing stage | Implementation |
|---|---|
| White lane markings | HLS color thresholding |
| Yellow lane markings | HSV color thresholding |
| Noise removal | Morphological opening (color method) |
| Road selection | Trapezoidal ROI |
| Line extraction | Probabilistic Hough transform |
| Lane estimation | Slope filtering and `cv2.fitLine()` |
| Video stability | Temporal smoothing |

## Temporal smoothing

Temporal smoothing is particularly important when moving from static image processing to video processing. Without smoothing, small variations in detected Hough segments can cause fitted lane boundaries to jump between consecutive frames.

The application uses exponential smoothing:

$$
L_t = \alpha\hat{L}_t + (1-\alpha)L_{t-1}
$$

Where:

- $\hat{L}_t$ is the current raw lane estimate.
- $L_{t-1}$ is the previous smoothed estimate.
- $L_t$ is the new smoothed estimate.
- $\alpha$ controls responsiveness.

### Visual comparison

![Temporal smoothing comparison for four alpha values](diagrams/temporal-smoothing.svg)

*Simulated lane coordinates for learning purposes, not measurements from the classroom video. Each series starts at the first raw estimate.*

| Alpha | Behavior |
|---:|---|
| 0.10 | Strong smoothing, slower response |
| 0.25 | Default smoothing |
| 0.50 | More responsive |
| 1.00 | No smoothing |

For example, if the previous smoothed coordinate is 50 and the current raw coordinate is 56, with $\alpha=0.25$ the new estimate is $0.25\times56+0.75\times50=51.5$.

Excessive smoothing can introduce lag, particularly when the road curves. The implementation resets the previous estimate when a boundary disappears, rather than carrying a stale lane forward.

Compare the same video with different smoothing weights:

```bash
python lane_detection.py -f assets/videolane.mp4 --alpha 0.10
python lane_detection.py -f assets/videolane.mp4 --alpha 0.25
python lane_detection.py -f assets/videolane.mp4 --alpha 0.50
python lane_detection.py -f assets/videolane.mp4 --alpha 1.00
```

Observe the trade-off between frame-to-frame stability and responsiveness to genuine changes in lane geometry. Smoothing does not guarantee correct lane detection.

## Parameters

| Option | Default | Meaning |
|---|---|---|
| `--method` | color | Color or canny |
| `--roi-top` | 0.55 | Fraction of frame height |
| `--roi-bottom` | 0.84 | Fraction of frame height |
| `--canny` | 50 150 | Low and high thresholds |
| `--hough` | 30 | Hough vote threshold |
| `--min-length` | 25 | Minimum segment length in pixels |
| `--max-gap` | 100 | Maximum segment gap in pixels |
| `--alpha` | 0.25 | Current-frame smoothing weight; 1 disables smoothing |

## Reproduce outputs

```bash
python lane_detection.py -f assets/videolane.mp4 --no-display --output-video demos/lane_detection_result.mp4 --output-image screenshots/overlay.png --capture 30

python lane_detection.py -f assets/videolane.mp4 --no-display --detailed --output-image screenshots/detailed.png --capture 30 --limit 31

python lane_detection.py -f assets/videolane.mp4 --no-display --detailed --method canny --output-image screenshots/canny.png --capture 30 --limit 31

python lane_detection.py -f assets/videolane.mp4 --no-display --output-image screenshots/missing_pair.png --capture 150 --limit 151

python lane_detection.py -f assets/videolane.mp4 --no-display --alpha 1 --output-image screenshots/unsmoothed.png --capture 30 --limit 31

ffmpeg -y -ss 2 -t 8 -i demos/lane_detection_result.mp4 -vf 'fps=8,scale=720:-1' demos/lane_detection_result.gif
```

## Validation and limitations

Linux OpenCV 4.13.0: full color-mode run processed 1,362 frames, with ordered paired estimates in 487 frames (35.8%). This is an availability count, not accuracy: no ground-truth labels are available. Color and Canny detailed views, unsmoothed mode and export were also executed. macOS GUI testing is pending. Curves, faded markings, windshield wipers, shadows and other road edges can cause missing or incorrect estimates. The fixed ROI and straight-line model are scene-specific. No camera calibration or safety validation is performed. This is an educational visualization, not a driving assistance system. Video export has no audio.
