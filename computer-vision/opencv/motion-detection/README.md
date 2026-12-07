# Motion Detection with OpenCV MOG2

A classical computer vision coursework application for detecting foreground motion in webcam streams and recorded videos. It extends the original single-box implementation with individual contour boxes, background warm-up, configurable area filtering and reproducible three-panel exports. No neural network or object classification is involved.

## Installation

```bash
python -m pip install -r requirements.txt
```

## Usage

```bash
python motion_detection_mog2.py
python motion_detection_mog2.py -i assets/synthetic_motion.mp4
```

Press **S** to save a uniquely named screenshot under `screenshots/`; **Q** or Esc to quit. Keep the webcam stationary during the first three seconds. On macOS, grant camera access to your terminal if needed.

## Video demonstrations

![Synthetic motion detection animated preview](demos/synthetic_motion_result.gif)

[Full 24-second annotated video](demos/synthetic_motion_result.mp4) — original frame, foreground mask and motion detection side by side. The GIF shows an eight-second excerpt.


### Handheld coffee cup — camera motion

![Handheld video motion detection](demos/recorded_motion_result.gif)

A shorter warm-up (0.5 seconds) was used for this 4.2-second clip. Camera movement changes the apparent background across the frame, producing false foreground responses. The result illustrates a limitation of stationary-camera background subtraction.

### Export a recorded video

```bash
python motion_detection_mog2.py -i assets/synthetic_motion.mp4 --output-video demos/synthetic_motion_result.mp4 --no-display
```

The output is silent, constant-frame-rate MP4 using OpenCV's `mp4v` encoder. For browser-friendly H.264 and an animated README preview, optionally install FFmpeg (`brew install ffmpeg` on macOS):

```bash
ffmpeg -i demos/synthetic_motion_result.mp4 -c:v libx264 -pix_fmt yuv420p -movflags +faststart demos/synthetic_web.mp4

ffmpeg -ss 4 -i demos/synthetic_web.mp4 -t 8 -vf 'fps=8,scale=900:-2:flags=lanczos' demos/synthetic_motion_result.gif
```

### Explore your own recorded videos

```bash
python motion_detection_mog2.py -i /path/to/yourvideo.mov --output-video /path/to/video_result.mp4 --no-display
```

For short clips, optionally add `--warmup 0.5`. The original recorded inputs are not bundled.

### Live webcam

```bash
python motion_detection_mog2.py --camera 0
```

Try `--camera 1` for another camera. On macOS, enable camera permission for Terminal or your IDE in System Settings > Privacy & Security > Camera. Press Q or Esc to exit. No video is saved unless `--output-video` is explicitly supplied; S explicitly saves a screenshot. Webcam export uses the reported camera FPS (30 FPS fallback), so playback duration may differ from real elapsed time. Headless webcam mode is not supported to ensure an interactive exit.

## Algorithm workflow

```mermaid
flowchart TD
    A[Video frame] --> B[Gaussian blur 21 x 21]
    B --> C[MOG2 background model]
    C --> D[Binary foreground mask]
    D --> E[Morphological opening and closing]
    E --> F{Warm-up finished?}
    F -->|No| G[Display learning status]
    F -->|Yes| H[External contours]
    H --> I[Filter by contour area]
    I --> J[Draw individual bounding boxes]
    G --> K[Three-panel output]
    J --> K
```

### Learning notes: how MOG2 works

MOG2 maintains an adaptive mixture of Gaussian distributions for each pixel location. A pixel may have several recurring appearances, for example a background alternating between sunlight and shade. The model updates over successive frames; components associated with recurring background appearances are used to classify incoming pixels. This is not simply subtraction of two consecutive frames.

```mermaid
flowchart LR
    A[Incoming pixel] --> B[Compare with Gaussian mixture]
    B --> C{Matches background component?}
    C -->|Yes| D[Background mask: 0]
    C -->|No| E[Foreground mask: 255]
    B --> F[Update mixture over time]
    F --> B
```

This is a conceptual diagram, not a complete description of OpenCV's internal implementation. A newly stationary object can gradually become part of the background. The model continues updating after warm-up; warm-up only suppresses detection boxes initially.

| Parameter or operation | Meaning |
|---|---|
| `history=500` | Background model history parameter; not a fixed time until adaptation |
| `varThreshold=100` | Squared Mahalanobis-distance threshold for background matching; higher values generally tolerate more variation |
| `detectShadows=False` | Disable separate shadow labeling |
| Gaussian blur (21 x 21) | Reduce noise, but may suppress tiny objects |
| Opening (erosion then dilation) | Remove small foreground specks |
| Closing (dilation then erosion) | Fill small holes and gaps |
| `--min-area 0.003` | Reject contours smaller than 0.3% of frame area (691.2 pixels at 640 x 360) |
| `boundingRect` | Axis-aligned box around each retained contour |

## Reproducible demonstration

The original synthetic video is 640 x 360, 20 FPS, 24 seconds. `generate_demo.py` creates this deterministic input using OpenCV drawing functions and NumPy, independently of the motion detector. It generates 480 frames with a static background, moving rectangle, two moving objects, small moving circle and newly appearing stationary rectangle. Run `python generate_demo.py` only when you want to regenerate `assets/synthetic_motion.mp4` (it overwrites that file). It does not generate detection screenshots or annotated videos. All screenshots below are actual application outputs, not conceptual illustrations.

```bash
python motion_detection_mog2.py -i assets/synthetic_motion.mp4 --no-display --capture 90:static_background 130:single_object 210:multiple_objects 290:small_object_filtering 321:stationary_initial 470:background_adaptation

python motion_detection_mog2.py -i assets/synthetic_motion.mp4 --min-area 0.0005 --no-display --capture 290:small_object_low_threshold
```

Frame numbers are one-based. Each command processes the video sequentially so the background model has the same history. Named exports overwrite the corresponding named demonstration files intentionally; manual S captures use unique names.

### Static background

![Static background](screenshots/static_background.png)

0 regions after warm-up.

### Single moving object

![Single moving object](screenshots/single_object.png)

1 region.

### Multiple moving objects

![Multiple moving objects](screenshots/multiple_objects.png)

2 regions.

### Small object — default threshold

![Small object — default threshold](screenshots/small_object_filtering.png)

0 retained regions.

### Small object — lower threshold

![Small object — lower threshold](screenshots/small_object_low_threshold.png)

1 retained region at the same frame with --min-area 0.0005.

### New stationary object

![New stationary object](screenshots/stationary_initial.png)

1 region when the object first appears.

### Background adaptation

![Background adaptation](screenshots/background_adaptation.png)

0 regions while the object remains visible.

## Validation and limitations

All seven demonstration captures were generated in a Linux environment using OpenCV 4.13.0. The application was also validated on macOS (Apple Silicon), including recorded video processing, live webcam detection, annotated video export, and screenshot generation. Results are qualitative observations on one synthetic video, not accuracy metrics. Camera movement, illumination changes, shadows, overlapping objects and background adaptation can cause false detections or missed motion. Contour count is not necessarily object count. The adaptation example uses a newly appearing stationary object, not a tracked moving object that stops.

Video export was tested on synthetic and recorded video inputs in Linux and macOS. The recorded video demonstration provides a qualitative example of the limitations of background subtraction under camera movement.
