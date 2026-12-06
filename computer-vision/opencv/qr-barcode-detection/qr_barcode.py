"""Decode QR codes and 1D barcodes in an image using OpenCV + pyzbar."""
import argparse
import cv2
import numpy as np

try:
    from pyzbar.pyzbar import decode as zbar_decode
except ImportError as exc:
    raise SystemExit(
        "pyzbar/ZBar is unavailable. Install: pip install opencv-python numpy pyzbar; "
        "on macOS also run: brew install zbar"
    ) from exc


def get_deskew_angle(image):
    """Heuristic angle estimate based on the largest gradient region."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    grad_x = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=-1)
    grad_y = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=-1)
    gradient = cv2.convertScaleAbs(cv2.subtract(grad_x, grad_y))
    blurred = cv2.blur(gradient, (9, 9))
    _, thresh = cv2.threshold(blurred, 225, 255, cv2.THRESH_BINARY)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (21, 7))
    closed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
    closed = cv2.erode(closed, None, iterations=4)
    closed = cv2.dilate(closed, None, iterations=4)
    contours, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return 0.0
    rect = cv2.minAreaRect(max(contours, key=cv2.contourArea))
    angle = rect[-1]
    return -(90 + angle) if angle < -45 else -angle


def rotate_bound(image, angle):
    h, w = image.shape[:2]
    cx, cy = w / 2, h / 2
    matrix = cv2.getRotationMatrix2D((cx, cy), -angle, 1.0)
    cos, sin = abs(matrix[0, 0]), abs(matrix[0, 1])
    new_w, new_h = int(h * sin + w * cos), int(h * cos + w * sin)
    matrix[0, 2] += new_w / 2 - cx
    matrix[1, 2] += new_h / 2 - cy
    return cv2.warpAffine(
        image, matrix, (new_w, new_h), flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255)
    )


def preprocessing_variants(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray)
    binary = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY, 21, 2
    )
    return [("original", image), ("grayscale", gray),
            ("CLAHE", clahe), ("adaptive threshold", binary)]


def detect_codes(image):
    """Return distinct decoded symbols and their polygon coordinates."""
    results = {}
    for mode, candidate in preprocessing_variants(image):
        for symbol in zbar_decode(candidate):
            raw = symbol.data
            key = (symbol.type, raw)
            if key in results:
                continue
            text = raw.decode("utf-8", errors="replace")
            polygon = [(p.x, p.y) for p in symbol.polygon]
            if len(polygon) < 3:
                x, y, w, h = symbol.rect
                polygon = [(x, y), (x+w, y), (x+w, y+h), (x, y+h)]
            results[key] = {"type": symbol.type, "text": text,
                            "polygon": polygon, "mode": mode}
    return list(results.values())


def draw_results(image, results):
    output = image.copy()
    for result in results:
        # Option B: fit a four-corner rotated rectangle to the decoder polygon.
        points = np.array(result["polygon"], dtype=np.float32)
        rotated_rect = cv2.minAreaRect(points)
        box = cv2.boxPoints(rotated_rect)
        box = np.int32(np.round(box))
        color = (0, 0, 255) if result["type"] == "QRCODE" else (0, 180, 0)
        cv2.drawContours(output, [box], 0, color, 3)
        x, y = box[:, 0].min(), box[:, 1].min()
        label = result["type"] + ": " + result["text"]
        # Avoid overly long labels obscuring the image; full text is printed.
        cv2.putText(output, label[:55], (max(0, int(x)), max(20, int(y)-10)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2, cv2.LINE_AA)
    return output


def resize_for_display(image, max_height=800):
    h, w = image.shape[:2]
    if h <= max_height:
        return image
    scale = max_height / h
    return cv2.resize(image, (int(w * scale), max_height))


def main():
    parser = argparse.ArgumentParser(description="QR code and barcode decoder")
    parser.add_argument("-i", "--image", required=True, help="Input image path")
    parser.add_argument("-o", "--output", help="Optional path to save annotated result")
    parser.add_argument("--no-display", action="store_true", help="Skip GUI windows")
    args = parser.parse_args()

    original = cv2.imread(args.image)
    if original is None:
        parser.error(f"Cannot read image: {args.image}")

    # Try the untouched image first: automatic deskewing is heuristic and can
    # make some already-readable codes harder to decode.
    print("Scanning original image...")
    results = detect_codes(original)
    display_base = original

    if not results:
        angle = get_deskew_angle(original)
        print(f"No code decoded; trying deskew (estimated angle: {angle:.2f}°)...")
        aligned = rotate_bound(original, angle)
        results = detect_codes(aligned)
        display_base = aligned

    # Some 1D barcodes are vertical; try right-angle rotations as a fallback.
    if not results:
        for rotation in (cv2.ROTATE_90_CLOCKWISE, cv2.ROTATE_90_COUNTERCLOCKWISE):
            rotated = cv2.rotate(original, rotation)
            results = detect_codes(rotated)
            if results:
                display_base = rotated
                break

    if results:
        print(f"Decoded {len(results)} code(s):")
        for index, result in enumerate(results, 1):
            print(f"  {index}. Type: {result['type']} | Content: {result['text']} "
                  f"| Preprocessing: {result['mode']}")
    else:
        print("No readable QR code or barcode found. Try better focus, lighting, "
              "higher resolution, or a clearer image.")

    annotated = draw_results(display_base, results)
    if args.output:
        if not cv2.imwrite(args.output, annotated):
            parser.error(f"Could not write output: {args.output}")
        print(f"Saved annotated image: {args.output}")

    if not args.no_display:
        cv2.imshow("Original Image", resize_for_display(original))
        cv2.imshow("QR / Barcode Result", resize_for_display(annotated))
        cv2.waitKey(0)
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
