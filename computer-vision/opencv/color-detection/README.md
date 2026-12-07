# HSV Color Detection

A classical OpenCV coursework application extended from the original red/green video contour exercise to support images, recorded videos and live cameras. No neural network or training is required.

## Demonstrations

![Animated color detection](demos/color_detection_result.gif)

[Full annotated video](demos/color_detection_result.mp4). The first six seconds show moving colored shapes; the next six simulate industrial status lights. All input fixtures are generated programmatically, not taken from the classroom footage.

| Red (two hue ranges) | Green |
|---|---|
| ![](screenshots/red.png) | ![](screenshots/green.png) |
| Blue | Red and green |
| ![](screenshots/blue.png) | ![](screenshots/multiple.png) |

### Saturation and brightness

![HSV variations](screenshots/variations.png)

Low saturation and low value can cause red samples to fall below the threshold of 40. Quantization near boundaries can affect results.

### Video experiments

| Moving targets | Simulated machine lights |
|---|---|
| ![](screenshots/moving.png) | ![](screenshots/industrial.png) |

## Installation

```bash
pip install -r requirements.txt
```

## Usage

Run from this directory. `-f` is an alias for `-i`, retaining the classroom convention.

```bash
python color_detection.py -i assets/color_shapes.png --colors red
python color_detection.py -i assets/color_shapes.png --colors green
python color_detection.py -i assets/color_shapes.png --colors blue
python color_detection.py -i assets/color_shapes.png --colors red green
python color_detection.py -i assets/color_variations.png --colors red
python color_detection.py -i assets/color_shapes.png --interactive
python color_detection.py -i assets/synthetic_colors.mp4
python color_detection.py -i /path/to/yourvideo.mov
python color_detection.py --camera 0
```

Press S to save a timestamped screenshot; Q or Esc to exit. On macOS grant camera access to the terminal or IDE if required. Interactive mode uses six HSV trackbars and replaces presets with one custom range; hue wraparound is supported. Keep minimum S/V at or below maximum S/V.

### Color selection

By default, the application detects red and green,
preserving the original classroom implementation.

Available color presets: red, green, blue and yellow.
Multiple presets can be selected simultaneously.

```bash
# Detect blue using a webcam
python color_detection.py --camera 0 --colors blue

# Detect all supported color presets
python color_detection.py --camera 0 --colors red green blue yellow
```

### Interactive HSV controls

Interactive mode opens two windows:

- `HSV detection`: four-panel detection visualization.
- `HSV controls`: six adjustable HSV threshold trackbars.

On macOS, the controls window may be hidden behind
the detection window. Reduce the display width and
move the detection window aside if necessary.

```bash
python color_detection.py -i assets/color_shapes.png --interactive --width 320
```

Interactive mode starts with red HSV thresholds by
default. Custom initial thresholds can also be specified.

```bash
python color_detection.py -i assets/color_shapes.png --interactive --hsv 95 40 40 130 255 255 --width 320
```


### Reproduce screenshots and video

```bash
for color in red green blue; do
  python color_detection.py -i assets/color_shapes.png --colors "$color" --no-display --output-image "screenshots/$color.png"
done
python color_detection.py -i assets/color_shapes.png --no-display --output-image screenshots/multiple.png
python color_detection.py -i assets/color_variations.png --colors red --no-display --output-image screenshots/variations.png
python color_detection.py -i assets/synthetic_colors.mp4 --no-display --output-video demos/color_detection_result.mp4 --capture 45:moving 120:industrial
```

Optional GIF conversion (requires FFmpeg):

```bash
ffmpeg -i demos/color_detection_result.mp4 -vf 'fps=5,scale=720:-1:flags=lanczos' demos/color_detection_result.gif
```

Custom range example (red across hue boundary):

```bash
python color_detection.py -i assets/color_shapes.png --hsv 160 40 40 15 255 255
```

## Algorithm

```mermaid
flowchart TD
 A[Image or video frame] --> B[BGR to HSV]
 B --> C[Threshold each selected color]
 C --> D[Combine binary masks with OR]
 D --> E[Bitwise AND with original]
 C --> F[Find external contours per color]
 F --> G[Filter by contour area]
 G --> H[Draw contours and labels]
 E --> I[Four-panel visualization]
 H --> I
```

### HSV learning notes

![HSV hue and intensity](diagrams/hsv.png)

Hue represents color family; saturation measures color purity; value is the maximum RGB channel (not perceptual brightness). OpenCV's standard 8-bit HSV uses H=0–179, S/V=0–255. BGR mixes color and intensity in three channels; HSV makes color-family thresholds easier to specify, but does not eliminate lighting sensitivity.

Red wraps around the hue circle. The original classroom thresholds are retained (with the upper hue endpoint corrected to 179): red H=0–15 or 160–179, green H=30–90, S/V=40–255. Blue and yellow presets are additional illustrative ranges. `cv2.inRange` tests all three channels inclusively and returns 255 for matching pixels, 0 otherwise. OR combines ranges; `bitwise_and` retains original pixels under the combined mask. `findContours` identifies connected region boundaries. Minimum contour area filters annotations only, not the binary mask or extraction. Areas are measured in resized-frame pixels.

## Reproducibility

`python generate_demo.py` recreates the two PNG inputs and 12-second 480x270, 15 FPS video. It overwrites the generated assets. It is independent of the detection algorithm.

## Validation and limitations

Headless image processing and video export were executed on Linux with OpenCV 4.13.0. The moving-target capture at zero-based frame 45 retained two regions with the default red/green selection; frame 120 retained three simulated status-light regions. The application was also validated on macOS (Apple Silicon), including static image processing, recorded video playback, interactive HSV trackbars, live webcam detection, annotated video export and screenshot generation. Results are qualitative, not accuracy metrics. Similar hues, reflections, illumination, low saturation, overlapping objects and compression may affect masks. Broad preset ranges may include adjacent colors. Contour counts are not semantic object counts. FPS displayed in GUI includes loop timing and is not an isolated algorithm benchmark. Video export does not preserve audio.

The original classroom command was `python color.py -f videocolor.mp4`; the slide shows red/green lights in a factory. That original video was not supplied, so the industrial example is a synthetic substitute.
