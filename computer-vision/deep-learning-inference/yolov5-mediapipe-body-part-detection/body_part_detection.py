"""YOLOv5 object detection + MediaPipe body-part landmarks."""
import argparse
import os
import platform
import time
from pathlib import Path

os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")

import cv2
import mediapipe as mp

NAMES = (
    "Nose", "L eye inner", "L eye", "L eye outer",
    "R eye inner", "R eye", "R eye outer", "L ear", "R ear",
    "L mouth", "R mouth", "L shoulder", "R shoulder",
    "L elbow", "R elbow", "L wrist", "R wrist", "L pinky", "R pinky",
    "L index", "R index", "L thumb", "R thumb", "L hip", "R hip",
    "L knee", "R knee", "L ankle", "R ankle", "L heel", "R heel",
    "L toe", "R toe",
)
CONNECTIONS = (
    (0, 1), (1, 2), (2, 3), (3, 7), (0, 4), (4, 5),
    (5, 6), (6, 8), (9, 10), (11, 12), (11, 13), (13, 15),
    (12, 14), (14, 16), (15, 17), (15, 19), (15, 21),
    (16, 18), (16, 20), (16, 22), (17, 19), (18, 20),
    (11, 23), (12, 24), (23, 24), (23, 25), (25, 27),
    (24, 26), (26, 28), (27, 29), (28, 30), (29, 31),
    (30, 32), (27, 31), (28, 32),
)
# Region labels are estimated from combinations of visible landmarks.
REGIONS = {
    "Head": (0, 7, 8), "Mouth": (9, 10), "Neck": (11, 12),
    "Torso": (11, 12, 23, 24),
    "L upper arm": (11, 13), "R upper arm": (12, 14),
    "L forearm": (13, 15), "R forearm": (14, 16),
    "L hand": (15, 17, 19, 21), "R hand": (16, 18, 20, 22),
    "L thigh": (23, 25), "R thigh": (24, 26),
    "L lower leg": (25, 27), "R lower leg": (26, 28),
    "L foot": (27, 29, 31), "R foot": (28, 30, 32),
}
BASIC_POINTS = (0, 2, 5, 7, 8, 11, 12, 13, 14, 15, 16,
                23, 24, 25, 26, 27, 28)


def parse_arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-m", "--weights", default="yolov5s")
    parser.add_argument("-f", "--file", type=Path, help="MP4 or other video")
    parser.add_argument("-w", "--width", type=int, help="Display width")
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--pose-model", type=Path,
                        default=Path(__file__).with_name("pose_landmarker_lite.task"))
    parser.add_argument("--pose-only", action="store_true",
                        help="Skip YOLOv5; show body landmarks only")
    parser.add_argument("--num-poses", type=int, default=2)
    parser.add_argument("--visibility", type=float, default=0.5)
    parser.add_argument("--all-landmarks", action="store_true",
                        help="Label all 33 points instead of the main joints")
    parser.add_argument("--no-regions", action="store_true")
    parser.add_argument("--device", choices=("auto", "cpu", "cuda", "mps"), default="auto")
    parser.add_argument("--output-video", type=Path)
    parser.add_argument("--no-display", action="store_true")
    args = parser.parse_args()
    if args.width is not None and args.width <= 0:
        parser.error("Width must be positive.")
    if args.num_poses < 1 or not 0 <= args.visibility <= 1:
        parser.error("Use num-poses >= 1 and visibility between 0 and 1.")
    if args.file and not args.file.is_file():
        parser.error(f"Video not found: {args.file}")
    if not args.pose_model.is_file():
        parser.error(f"Pose model not found: {args.pose_model}. See README download step.")
    return args


def load_yolo_model(weights, requested_device):
    import torch

    if requested_device == "auto":
        if torch.cuda.is_available():
            requested_device = "cuda"
        elif torch.backends.mps.is_available():
            requested_device = "mps"
        else:
            requested_device = "cpu"
    print(f"YOLOv5 device: {requested_device}")
    if weights.endswith(".pt"):
        model = torch.hub.load("ultralytics/yolov5", "custom", path=weights,
                               trust_repo=True)
    else:
        model = torch.hub.load("ultralytics/yolov5", weights, pretrained=True,
                               trust_repo=True)
    model.to(requested_device).eval()
    model.conf = 0.4
    return model


def label(frame, point, name, color):
    """Draw readable text with a dark outline."""
    h, w = frame.shape[:2]
    x, y = point
    size, baseline = cv2.getTextSize(name, cv2.FONT_HERSHEY_SIMPLEX, 0.42, 1)
    x = max(0, min(x + 5, w - size[0] - 1))
    y = max(size[1] + 1, min(y - 5, h - baseline - 1))
    cv2.putText(frame, name, (x, y), cv2.FONT_HERSHEY_SIMPLEX,
                0.42, (0, 0, 0), 3, cv2.LINE_AA)
    cv2.putText(frame, name, (x, y), cv2.FONT_HERSHEY_SIMPLEX,
                0.42, color, 1, cv2.LINE_AA)


def draw_objects(frame, rgb, model):
    results = model(rgb)
    for x1, y1, x2, y2, confidence, cls in results.xyxy[0].detach().cpu().tolist():
        p1, p2 = (int(x1), int(y1)), (int(x2), int(y2))
        color = (255, 180, 0)
        cv2.rectangle(frame, p1, p2, color, 2)
        label(frame, p1, f"{model.names[int(cls)]} {confidence:.2f}", color)


def draw_pose(frame, landmarks, args):
    h, w = frame.shape[:2]
    points = {}
    for i, lm in enumerate(landmarks):
        if ((lm.visibility is None or lm.visibility >= args.visibility)
                and (lm.presence is None or lm.presence >= args.visibility)
                and 0 <= lm.x < 1 and 0 <= lm.y < 1):
            points[i] = (int(lm.x * w), int(lm.y * h))

    for start, end in CONNECTIONS:
        if start in points and end in points:
            cv2.line(frame, points[start], points[end], (40, 210, 230), 2, cv2.LINE_AA)

    for i, point in points.items():
        cv2.circle(frame, point, 3, (80, 255, 80), -1)
        if args.all_landmarks or i in BASIC_POINTS:
            label(frame, point, NAMES[i], (80, 255, 80))

    if not args.no_regions:
        for name, indices in REGIONS.items():
            if all(i in points for i in indices):
                center = tuple(sum(points[i][j] for i in indices) // len(indices)
                               for j in (0, 1))
                if name == "Head":
                    center = (center[0], max(0, center[1] - 20))
                label(frame, center, name, (100, 210, 255))


def main():
    args = parse_arguments()
    vision = mp.tasks.vision
    options = vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(args.pose_model)),
        running_mode=vision.RunningMode.VIDEO,
        num_poses=args.num_poses,
    )
    model = None if args.pose_only else load_yolo_model(args.weights, args.device)
    source = str(args.file) if args.file else args.camera
    is_mac = platform.system() == "Darwin"
    cap = (cv2.VideoCapture(source, cv2.CAP_AVFOUNDATION)
           if is_mac and not args.file else cv2.VideoCapture(source))
    writer = None
    try:
        if not cap.isOpened():
            raise RuntimeError("Cannot open video/camera. Check the path or camera permissions.")
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not 0 < fps < 240:
            fps = 30.0
        frame_index = 0
        previous_ms = -1
        started = time.monotonic()
        with vision.PoseLandmarker.create_from_options(options) as pose:
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                # VIDEO mode needs a strictly increasing timestamp.
                elapsed_ms = (int(frame_index * 1000 / fps) if args.file
                              else int((time.monotonic() - started) * 1000))
                timestamp = max(previous_ms + 1, elapsed_ms)
                previous_ms = timestamp
                frame_index += 1
                image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                result = pose.detect_for_video(image, timestamp)
                if model is not None:
                    draw_objects(frame, rgb, model)
                for landmarks in result.pose_landmarks:
                    draw_pose(frame, landmarks, args)
                if args.width:
                    h, w = frame.shape[:2]
                    frame = cv2.resize(frame, (args.width, max(1, round(h * args.width / w))))
                if args.output_video:
                    if writer is None:
                        args.output_video.parent.mkdir(
                            parents=True, exist_ok=True
                        )
                        h, w = frame.shape[:2]
                        writer = cv2.VideoWriter(
                            str(args.output_video),
                            cv2.VideoWriter_fourcc(*"mp4v"),
                            fps, (w, h)
                        )
                        if not writer.isOpened():
                            raise RuntimeError("Cannot open video writer.")
                    writer.write(frame)

                if not args.no_display:
                    cv2.imshow("YOLOv5 + Body Part Detection", frame)
                    if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
                        break
    finally:
        cap.release()
        if writer is not None:
            writer.release()
            print(f"Video saved: {args.output_video}")
        if not args.no_display:
            cv2.destroyAllWindows()
            if is_mac:
                cv2.waitKey(1)


if __name__ == "__main__":
    main()
