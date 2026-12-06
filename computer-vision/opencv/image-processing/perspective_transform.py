import argparse
import cv2
import numpy as np

# ==========================================
# ==========================================
clicked_points = []
display_img = None


def order_points(pts):
    """Order points as top-left, top-right, bottom-right, bottom-left using row positions."""
    rect = np.zeros((4, 2), dtype="float32")

    y_sorted = pts[np.argsort(pts[:, 1])]
    top_pts = y_sorted[:2]
    bottom_pts = y_sorted[2:]

    top_pts = top_pts[np.argsort(top_pts[:, 0])]
    rect[0] = top_pts[0]  # TL
    rect[1] = top_pts[1]  # TR

    bottom_pts = bottom_pts[np.argsort(bottom_pts[:, 0])]
    rect[3] = bottom_pts[0]  # BL
    rect[2] = bottom_pts[1]  # BR

    return rect


def four_point_transform(image, pts):
    """Apply a four-point perspective transform."""
    rect = order_points(pts)
    (tl, tr, br, bl) = rect

    widthA = np.sqrt(((br[0] - bl[0]) ** 2) + ((br[1] - bl[1]) ** 2))
    widthB = np.sqrt(((tr[0] - tl[0]) ** 2) + ((tr[1] - tl[1]) ** 2))
    maxWidth = max(int(widthA), int(widthB))

    heightA = np.sqrt(((tr[0] - br[0]) ** 2) + ((tr[1] - br[1]) ** 2))
    heightB = np.sqrt(((tl[0] - bl[0]) ** 2) + ((tl[1] - bl[1]) ** 2))
    maxHeight = max(int(heightA), int(heightB))

    print(f"DEBUG -> Estimated width: {maxWidth}, estimated height: {maxHeight}")

    if maxWidth <= 0 or maxHeight <= 0:
        print("Warning: invalid selection (zero width or height).")
        return None

    display_height = maxHeight  # Avoid arbitrary vertical stretching.

    dst = np.array([
        [0, 0],
        [maxWidth - 1, 0],
        [maxWidth - 1, display_height - 1],
        [0, display_height - 1]
    ], dtype="float32")

    M = cv2.getPerspectiveTransform(rect, dst)
    warped = cv2.warpPerspective(image, M, (maxWidth, display_height))

    return warped


def mouse_callback(event, x, y, flags, param):
    """Handle mouse clicks."""
    global clicked_points, display_img
    orig_img = param

    if event == cv2.EVENT_LBUTTONDOWN:
        if len(clicked_points) < 4:
            clicked_points.append((x, y))
            
            cv2.circle(display_img, (x, y), 6, (0, 0, 255), -1)
            cv2.putText(
                display_img, str(len(clicked_points)), (x + 10, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2
            )
            cv2.imshow("Original Image (Click 4 Points)", display_img)

        if len(clicked_points) == 4:
            pts = np.array(clicked_points, dtype="float32")
            rect = order_points(pts).astype(int)
            
            cv2.polylines(display_img, [rect], isClosed=True, color=(0, 255, 0), thickness=2)
            cv2.imshow("Original Image (Click 4 Points)", display_img)

            warped = four_point_transform(orig_img, pts)
            if warped is not None:
                cv2.imshow("Warped (Bird's Eye View)", warped)
                from pathlib import Path
                Path("screenshots").mkdir(exist_ok=True)
                cv2.imwrite("screenshots/perspective_selected.png", display_img)
                cv2.imwrite("screenshots/perspective_rectified.png", warped)
                print("Transform complete. Press 'r' to reset or another key to exit.")


def main():
    global clicked_points, display_img

    parser = argparse.ArgumentParser(description="Robust 4-Point Perspective Transform for Lanes")
    parser.add_argument("-f", "--filename", required=True, help="Input image path")
    args = parser.parse_args()

    img = cv2.imread(args.filename)
    if img is None:
        print(f"Error: cannot read image: {args.filename}")
        return

    orig_h, orig_w = img.shape[:2]
    target_w = 800
    target_h = int(orig_h * (target_w / orig_w))
    img = cv2.resize(img, (target_w, target_h), interpolation=cv2.INTER_AREA)
    display_img = img.copy()

    win_name = "Original Image (Click 4 Points)"
    cv2.namedWindow(win_name, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(win_name, target_w, target_h)
    cv2.setMouseCallback(win_name, mouse_callback, img)

    print("Select four corners of the target quadrilateral.")
    cv2.imshow(win_name, display_img)

    while True:
        key = cv2.waitKey(0) & 0xFF
        if key == ord("r"):
            clicked_points = []
            display_img = img.copy()
            cv2.imshow(win_name, display_img)
            try:
                cv2.destroyWindow("Warped (Bird's Eye View)")
            except:
                pass
            print("Reset. Select four corners again.")
        else:
            break

    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
