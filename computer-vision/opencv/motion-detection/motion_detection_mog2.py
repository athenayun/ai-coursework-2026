"""Real-time MOG2 motion detection with a three-panel demo and screenshot capture."""
import argparse
from pathlib import Path
import time
from datetime import datetime

import cv2
import numpy as np


WARMUP_SECONDS = 3.0
MIN_AREA_FRACTION = 0.003  # 0.3% of frame area; tune for your scene


def add_title(image, title):
    output = image.copy()
    cv2.rectangle(output, (0, 0), (output.shape[1], 38), (25, 25, 25), -1)
    cv2.putText(output, title, (12, 26), cv2.FONT_HERSHEY_SIMPLEX,
                0.65, (255, 255, 255), 2, cv2.LINE_AA)
    return output


def main():
    parser = argparse.ArgumentParser(description="OpenCV MOG2 motion detection")
    parser.add_argument("-i", "--input-file", "-input-file", default=None,
                        help="Path to a video (.mov, .mp4, etc.). Omit for webcam.")
    parser.add_argument("--min-area", type=float, default=MIN_AREA_FRACTION,
                        help="Minimum contour area as a fraction of frame area (default: 0.003).")
    parser.add_argument("--no-display", action="store_true")
    parser.add_argument("--capture", nargs="*", default=[], metavar="FRAME:NAME", help="Save named screenshots at one-based frame numbers")
    parser.add_argument("--camera", type=int, default=0, help="Webcam device index")
    parser.add_argument("--output-video", type=Path, help="Export three-panel MP4 (no audio)")
    parser.add_argument("--warmup", type=float, default=WARMUP_SECONDS, help="Background warm-up seconds")
    args = parser.parse_args()
    if args.warmup < 0 or args.camera < 0:
        parser.error("Warm-up and camera index must be nonnegative")
    if args.output_video and args.output_video.suffix.lower() != ".mp4":
        parser.error("Output video must use .mp4")
    if args.output_video and args.input_file and args.output_video.resolve() == Path(args.input_file).resolve():
        parser.error("Input and output must differ")
    captures = {}
    for entry in args.capture:
        try:
            number, name = entry.split(":", 1)
            assert int(number) > 0 and name.isidentifier()
            captures[int(number)] = name
        except (ValueError, AssertionError):
            parser.error("Use positive FRAME:NAME with an identifier name")
    if args.no_display and not args.input_file:
        parser.error("Headless mode requires a video file")
    if not 0 < args.min_area < 1:
        parser.error("--min-area must be between 0 and 1 (exclusive)")

    source = args.input_file if args.input_file is not None else args.camera
    if args.input_file is not None and not Path(args.input_file).is_file():
        parser.error(f"Video file not found: {args.input_file}")
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        print(f"Cannot open video source: {source}")
        raise SystemExit(1)
    is_file = args.input_file is not None
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not 1 <= fps <= 240:
        fps = 30
    delay_ms = max(1, round(1000 / fps)) if is_file else 30
    warmup_frames = max(0, round(args.warmup * fps)) if is_file else None

    subtractor = cv2.createBackgroundSubtractorMOG2(
        history=500, varThreshold=100, detectShadows=False
    )
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    started = time.monotonic()
    output_dir = Path(__file__).resolve().parent / "screenshots"

    print(f"Source: {source}")
    print("Press S to save a three-panel screenshot, Q or Esc to quit.")
    if not is_file:
        print("Keep the camera still during warm-up.")
    writer = None
    frame_index = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                print("End of video." if is_file else "Cannot read camera frame.")
                break

            frame_index += 1
            blurred = cv2.GaussianBlur(frame, (21, 21), 0)
            raw_mask = subtractor.apply(blurred)
            _, mask = cv2.threshold(raw_mask, 200, 255, cv2.THRESH_BINARY)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
            mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)

            detected = frame.copy()
            elapsed = time.monotonic() - started
            learning = (frame_index <= warmup_frames) if is_file else (elapsed < args.warmup)
            if learning:
                cv2.putText(detected, "Learning background...", (15, 65),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 200, 255), 2)
            else:
                contours, _ = cv2.findContours(
                    mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
                )
                min_area = frame.shape[0] * frame.shape[1] * args.min_area
                count = 0
                for contour in contours:
                    if cv2.contourArea(contour) < min_area:
                        continue
                    x, y, w, h = cv2.boundingRect(contour)
                    cv2.rectangle(detected, (x, y), (x + w, y + h), (0, 220, 0), 2)
                    count += 1
                status = f"Motion regions: {count}"
                cv2.putText(detected, status, (15, 65),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 220, 0), 2)

            mask_bgr = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
            panels = [
                add_title(frame, "Original"),
                add_title(mask_bgr, "Foreground mask"),
                add_title(detected, "Motion detection"),
            ]
            # Downscale each panel for a manageable combined window.
            panel_width = 480
            panel_height = max(1, round(frame.shape[0] * panel_width / frame.shape[1]))
            panels = [cv2.resize(p, (panel_width, panel_height)) for p in panels]
            combined = np.hstack(panels)
            if args.output_video:
                # MP4 encoders generally require even dimensions.
                h, w = combined.shape[:2]
                video_frame = cv2.copyMakeBorder(combined, 0, h % 2, 0, w % 2, cv2.BORDER_CONSTANT)
                if writer is None:
                    args.output_video.parent.mkdir(parents=True, exist_ok=True)
                    writer = cv2.VideoWriter(str(args.output_video), cv2.VideoWriter_fourcc(*"mp4v"), fps, (video_frame.shape[1], video_frame.shape[0]))
                    if not writer.isOpened():
                        raise OSError(f"Cannot open video writer: {args.output_video}")
                writer.write(video_frame)
            if frame_index in captures:
                output_dir.mkdir(parents=True, exist_ok=True)
                path = output_dir / (captures[frame_index] + ".png")
                if not cv2.imwrite(str(path), combined):
                    raise OSError(f"Failed to save {path}")
                print(f"Saved {path.name}: frame {frame_index}, " + ("warmup" if learning else status))
            if args.no_display:
                continue
            cv2.imshow("OpenCV MOG2 - press S to save / Q to quit", combined)

            key = cv2.waitKey(delay_ms) & 0xFF
            if key == ord("q") or key == 27:
                break
            if key == ord("s"):
                output_dir.mkdir(parents=True, exist_ok=True)
                path = output_dir / f"motion_{datetime.now():%Y%m%d_%H%M%S_%f}.png"
                if cv2.imwrite(str(path), combined):
                    print(f"Saved demonstration: {path}")
                else:
                    print(f"Failed to save: {path}")
    finally:
        cap.release()
        if writer is not None:
            writer.release()
            print(f"Video export closed: {args.output_video}")
        if not args.no_display:
            cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
