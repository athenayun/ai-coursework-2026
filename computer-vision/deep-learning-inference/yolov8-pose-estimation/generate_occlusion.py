
from pathlib import Path

import cv2


INPUT_PATH = Path("assets/baseline.jpg")
OUTPUT_DIR = Path("assets/occlusion")

image = cv2.imread(str(INPUT_PATH))

if image is None:
    raise FileNotFoundError(INPUT_PATH)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

height, width = image.shape[:2]

# Coordinates normalized relative to the original image.
# Target: the relatively unobstructed pedestrian
# on the right side of the street scene.
occlusions = {
    "head": (0.50, 0.55, 0.57, 0.63),
    "upper_body": (0.49, 0.55, 0.57, 0.75),
    "lower_body": (0.49, 0.75, 0.57, 0.86),
    "large": (0.49, 0.55, 0.57, 0.86),
}

for name, (x1, y1, x2, y2) in occlusions.items():
    output = image.copy()

    start = (
        int(x1 * width),
        int(y1 * height),
    )

    end = (
        int(x2 * width),
        int(y2 * height),
    )

    cv2.rectangle(
        output,
        start,
        end,
        (114, 114, 114),
        thickness=-1,
    )

    output_path = OUTPUT_DIR / f"{name}.jpg"

    if not cv2.imwrite(str(output_path), output):
        raise IOError(f"Failed to save {output_path}")

    print(f"Saved: {output_path}")
