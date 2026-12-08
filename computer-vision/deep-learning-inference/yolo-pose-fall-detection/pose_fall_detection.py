import os
import platform
import sys
import argparse
import math
from collections import deque

# Enable CPU fallback for unsupported MPS operations.
os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"

import cv2
import torch
from ultralytics import YOLO

# COCO 17 keypoint names
KEYPOINT_EN_NAMES = {
    0: "Nose",
    1: "Left Eye",
    2: "Right Eye",
    3: "Left Ear",
    4: "Right Ear",
    5: "Left Shoulder",
    6: "Right Shoulder",
    7: "Left Elbow",
    8: "Right Elbow",
    9: "Left Wrist",
    10: "Right Wrist",
    11: "Left Hip",
    12: "Right Hip",
    13: "Left Knee",
    14: "Right Knee",
    15: "Left Ankle",
    16: "Right Ankle",
}

COLOR_NORMAL = (0, 200, 0)    # Green (BGR)
COLOR_FALL = (0, 0, 255)      # Red (BGR)


def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description="YOLOv8 Pose Estimation + Fall Detection (Webcam / Video)")
    parser.add_argument(
        '-m', '--weights',
        type=str,
        default='yolov8n-pose.pt',
        help='Pose model weights (e.g. yolov8n-pose.pt).'
    )
    parser.add_argument(
        '-f', '--file',
        type=str,
        default=None,
        help='Video path or camera index; defaults to camera 0.'
    )
    parser.add_argument(
        '-w', '--width',
        type=int,
        default=None,
        help='Display/output width in pixels, preserving aspect ratio.'
    )
    parser.add_argument(
        '--no-labels',
        action='store_true',
        help='Hide anatomical keypoint labels.'
    )
    # Fall detection parameters
    parser.add_argument(
        '--angle-thresh',
        type=float,
        default=60.0,
        help='Torso angle threshold in degrees (default 60).'
    )
    parser.add_argument(
        '--ratio-thresh',
        type=float,
        default=1.2,
        help='Bounding box width/height threshold (default 1.2).'
    )
    parser.add_argument(
        '--confirm-frames',
        type=int,
        default=6,
        help='Number of lying observations required to confirm a fall.'
    )
    parser.add_argument(
        '--recover-frames',
        type=int,
        default=15,
        help='Number of non-lying observations required to clear an alert.'
    )
    parser.add_argument('--device', choices=['auto', 'cpu', 'mps', 'cuda'], default='auto')
    parser.add_argument('--output-video', help='Path to annotated MP4 output')
    parser.add_argument('--no-display', action='store_true', help='Disable GUI; Ctrl-C to stop camera input')
    return parser.parse_args()


def get_device():
    """Select the best available device."""
    if torch.cuda.is_available():
        device = 'cuda'
        print("Using NVIDIA CUDA (GPU)")
    elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
        device = 'mps'
        print("Using Apple Silicon MPS (GPU)")
    else:
        device = 'cpu'
        print("No accelerator detected; using CPU.")
    return device


def resize_by_width(frame, target_width):
    """Resize to the specified width while preserving aspect ratio."""
    h, w = frame.shape[:2]
    if w == target_width:
        return frame
    scale = target_width / float(w)
    target_height = int(h * scale)
    interpolation = cv2.INTER_AREA if scale < 1.0 else cv2.INTER_LINEAR
    return cv2.resize(frame, (target_width, target_height), interpolation=interpolation)


def draw_keypoint_labels(frame, result, conf_threshold=0.35):
    """Draw anatomical keypoint labels."""
    keypoints = result.keypoints
    if keypoints is None or keypoints.xy is None or len(keypoints.xy) == 0:
        return frame

    xy_list = keypoints.xy.cpu().numpy()
    conf_list = keypoints.conf.cpu().numpy() if keypoints.conf is not None else None

    for person_idx, person_kpts in enumerate(xy_list):
        person_confs = conf_list[person_idx] if conf_list is not None else None
        for kpt_idx, (x, y) in enumerate(person_kpts):
            conf = float(person_confs[kpt_idx]) if person_confs is not None else 1.0
            if conf < conf_threshold or (x <= 1.0 and y <= 1.0):
                continue

            px, py = int(round(x)), int(round(y))
            part_name = KEYPOINT_EN_NAMES.get(kpt_idx, f"Part{kpt_idx}")
            label = f"{kpt_idx}: {part_name}"

            cv2.putText(frame, label, (px + 6, py - 6),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 0, 0), 3, cv2.LINE_AA)
            cv2.putText(frame, label, (px + 6, py - 6),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 255, 255), 1, cv2.LINE_AA)

    return frame


# ----------------------------------------------------------------------
# Fall detection
# ----------------------------------------------------------------------
class FallDetector:
    """Maintain per-track fall state using posture and movement.

    A visible ankle is required for new alerts. Torso angle and box
    aspect ratio determine lying posture. Recent downward movement
    can shorten confirmation; sustained non-lying posture clears alerts.
    """

    def __init__(self, angle_thresh=60.0, ratio_thresh=1.2,
                 confirm_frames=6, recover_frames=15, kpt_conf=0.3):
        self.angle_thresh = angle_thresh
        self.ratio_thresh = ratio_thresh
        self.confirm_frames = max(1, confirm_frames)
        self.recover_frames = max(1, recover_frames)
        self.kpt_conf = kpt_conf
        self.states = {}  # track_id -> state dict

    def _get_state(self, tid):
        if tid not in self.states:
            self.states[tid] = {
                "cy_hist": deque(maxlen=10),   # History of box center y coordinates
                "h_hist": deque(maxlen=10),    # History of box heights
                "lying_cnt": 0,
                "upright_cnt": 0,
                "drop_flag_ttl": 0,
                "fallen": False,
            }
        return self.states[tid]

    def _feet_visible(self, kpts, confs):
        """Require at least one confident ankle keypoint."""
        if kpts is None or confs is None:
            return False
        for i in (15, 16):
            if confs[i] >= self.kpt_conf and (kpts[i][0] > 1 or kpts[i][1] > 1):
                return True
        return False

    def _torso_angle(self, kpts, confs):
        """Return torso angle from vertical, or None if unavailable."""
        def pt(i):
            return kpts[i] if confs[i] >= self.kpt_conf and (kpts[i][0] > 1 or kpts[i][1] > 1) else None

        ls, rs, lh, rh = pt(5), pt(6), pt(11), pt(12)
        shoulders = [p for p in (ls, rs) if p is not None]
        hips = [p for p in (lh, rh) if p is not None]
        if not shoulders or not hips:
            return None
        sx = sum(p[0] for p in shoulders) / len(shoulders)
        sy = sum(p[1] for p in shoulders) / len(shoulders)
        hx = sum(p[0] for p in hips) / len(hips)
        hy = sum(p[1] for p in hips) / len(hips)
        dx, dy = hx - sx, hy - sy
        if abs(dx) < 1e-6 and abs(dy) < 1e-6:
            return None
        # Angle from vertical: atan2(abs(dx), abs(dy))
        return math.degrees(math.atan2(abs(dx), abs(dy)))

    def update(self, tid, box_xyxy, kpts, confs):
        """Update a track using its box, 17 keypoints and confidences."""
        st = self._get_state(tid)
        x1, y1, x2, y2 = box_xyxy
        w, h = max(x2 - x1, 1.0), max(y2 - y1, 1.0)
        cy = (y1 + y2) / 2.0
        ratio = w / h

        # Require a visible ankle for new fall alerts.
        feet_visible = self._feet_visible(kpts, confs)

        # Lying posture
        angle = self._torso_angle(kpts, confs) if kpts is not None and confs is not None else None
        lying_by_angle = angle is not None and angle > self.angle_thresh
        lying_by_ratio = ratio > self.ratio_thresh
        if angle is not None:
            # Use box ratio only when torso angle is not clearly upright.
            is_lying = lying_by_angle or (lying_by_ratio and angle > 40.0)
        else:
            is_lying = lying_by_ratio

        # Rapid downward movement
        # Reference height: maximum recent non-lying box height.
        if not is_lying:
            st["h_hist"].append(h)
        ref_h = max(st["h_hist"]) if st["h_hist"] else h
        rapid_drop = False
        if len(st["cy_hist"]) >= 4:
            drop = cy - st["cy_hist"][0]  # Positive y points downward.
            if drop / ref_h > 0.35:
                rapid_drop = True
        st["cy_hist"].append(cy)
        if rapid_drop:
            st["drop_flag_ttl"] = 20
        elif st["drop_flag_ttl"] > 0:
            st["drop_flag_ttl"] -= 1

        # Counters and state
        if not feet_visible:
            # Without visible ankles, do not trigger new alerts.
            # Preserve existing alerts without advancing recovery.
            if not st["fallen"]:
                st["lying_cnt"] = 0
                st["upright_cnt"] = 0
            info = {"angle": angle, "ratio": ratio, "lying": is_lying,
                    "drop": rapid_drop, "feet": False}
            return st["fallen"], info

        if is_lying:
            st["lying_cnt"] += 1
            st["upright_cnt"] = 0
        else:
            st["upright_cnt"] += 1
            st["lying_cnt"] = 0

        need = self.confirm_frames
        if st["drop_flag_ttl"] > 0:
            need = max(2, self.confirm_frames // 2)

        if not st["fallen"] and st["lying_cnt"] >= need:
            st["fallen"] = True
        elif st["fallen"] and st["upright_cnt"] >= self.recover_frames:
            st["fallen"] = False

        info = {"angle": angle, "ratio": ratio, "lying": is_lying,
                "drop": rapid_drop, "feet": True}
        return st["fallen"], info

    def cleanup(self, active_ids):
        """Remove inactive track IDs to bound state size."""
        for tid in list(self.states.keys()):
            if tid not in active_ids:
                del self.states[tid]


def draw_person_box(frame, box_xyxy, is_fallen, tid, info):
    """Draw a colored box and status label."""
    x1, y1, x2, y2 = [int(round(v)) for v in box_xyxy]
    color = COLOR_FALL if is_fallen else COLOR_NORMAL
    thickness = 4 if is_fallen else 2
    cv2.rectangle(frame, (x1, y1), (x2, y2), color, thickness)

    text = f"ID {tid}: FALL DETECTED!" if is_fallen else f"ID {tid}: Normal"
    (tw, th), baseline = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
    top = max(y1 - th - baseline - 6, 0)
    cv2.rectangle(frame, (x1, top), (x1 + tw + 8, top + th + baseline + 6), color, -1)
    cv2.putText(frame, text, (x1 + 4, top + th + 2),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2, cv2.LINE_AA)
    return frame


def draw_alert_banner(frame, fall_count):
    """Draw a red alert banner."""
    h, w = frame.shape[:2]
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, 44), COLOR_FALL, -1)
    frame = cv2.addWeighted(overlay, 0.6, frame, 0.4, 0)
    cv2.putText(frame, f"WARNING: FALL DETECTED ({fall_count})", (12, 31),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2, cv2.LINE_AA)
    return frame


def open_camera(cam_index, is_mac):
    """Open the requested camera."""
    if is_mac:
        return cv2.VideoCapture(cam_index, cv2.CAP_AVFOUNDATION)
    if platform.system() == 'Windows':
        cap = cv2.VideoCapture(cam_index, cv2.CAP_DSHOW)
        if cap.isOpened():
            return cap
        cap.release()
    return cv2.VideoCapture(cam_index)


def main():
    # Parse arguments
    args = parse_arguments()

    if args.width is not None and args.width <= 0:
        print("Error: width must be positive.")
        sys.exit(1)

    # Select device
    device = get_device() if args.device == "auto" else args.device

    # Load pretrained pose model (download if needed).
    print(f"Loading pose model: {args.weights} ...")
    try:
        model = YOLO(args.weights)
    except Exception as e:
        print(f"Model loading failed: {e}")
        sys.exit(1)

    # Select video or camera source
    is_mac = platform.system() == 'Darwin'
    is_camera = False

    if args.file is None:
        is_camera = True
        cap = open_camera(0, is_mac)
        window_title = "YOLOv8 Pose Fall Detection"
        source_desc = "Camera (0)"
    elif args.file.isdigit():
        is_camera = True
        cam_idx = int(args.file)
        cap = open_camera(cam_idx, is_mac)
        window_title = f"YOLOv8 Pose Fall Detection ({cam_idx})"
        source_desc = f"Camera ({cam_idx})"
    else:
        if not os.path.exists(args.file):
            print(f"Error: video file '{args.file}' does not exist.")
            sys.exit(1)
        cap = cv2.VideoCapture(args.file)
        window_title = f"YOLOv8 Pose Fall Detection - {os.path.basename(args.file)}"
        source_desc = f"Video ({args.file})"

    if not cap.isOpened():
        print(f"Error: cannot open {source_desc}.")
        if is_camera:
            print("Check camera permissions and whether another application is using it.")
        sys.exit(1)

    print(f"Opened {source_desc}. Press q to quit.")

    detector = FallDetector(
        angle_thresh=args.angle_thresh,
        ratio_thresh=args.ratio_thresh,
        confirm_frames=args.confirm_frames,
        recover_frames=args.recover_frames,
    )
    already_alerted = set()  # Track IDs already reported to the terminal.

    writer = None
    frames_written = 0
    fps = cap.get(cv2.CAP_PROP_FPS)
    if not math.isfinite(fps) or fps <= 0:
        fps = 30.0
    # Main inference loop
    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                if not is_camera:
                    print("End of video.")
                else:
                    print("Cannot read video frame.")
                break

            # Track people across frames.
            results = model.track(frame, persist=True, device=device, verbose=False)
            result = results[0]

            # Draw skeletons; custom boxes indicate fall state.
            rendered_frame = result.plot(boxes=False, labels=False, conf=False)

            fall_count = 0
            active_ids = set()

            boxes = result.boxes
            kpt_obj = result.keypoints
            if boxes is not None and len(boxes) > 0:
                xyxy = boxes.xyxy.cpu().numpy()
                ids = boxes.id.int().cpu().tolist() if boxes.id is not None else [None] * len(xyxy)
                kpts_xy = kpt_obj.xy.cpu().numpy() if kpt_obj is not None and kpt_obj.xy is not None else None
                kpts_cf = kpt_obj.conf.cpu().numpy() if kpt_obj is not None and kpt_obj.conf is not None else None

                for i, box in enumerate(xyxy):
                    tid = ids[i]
                    if tid is None:
                        # Never associate temporal history with a detection index.
                        continue
                    active_ids.add(tid)
                    kpts = kpts_xy[i] if kpts_xy is not None and i < len(kpts_xy) else None
                    confs = kpts_cf[i] if kpts_cf is not None and i < len(kpts_cf) else None
                    if kpts is not None and confs is None:
                        confs = [1.0] * len(kpts)

                    is_fallen, info = detector.update(tid, box, kpts, confs)
                    rendered_frame = draw_person_box(rendered_frame, box, is_fallen, tid, info)

                    if is_fallen:
                        fall_count += 1
                        if tid not in already_alerted:
                            print(f"[WARNING] Fall detected! (ID {tid})")
                            already_alerted.add(tid)
                    else:
                        already_alerted.discard(tid)

            detector.cleanup(active_ids)
            already_alerted &= active_ids

            # Draw anatomical keypoint labels.
            if not args.no_labels:
                rendered_frame = draw_keypoint_labels(rendered_frame, result, conf_threshold=0.35)

            # Show alert banner when a fall is detected.
            if fall_count > 0:
                rendered_frame = draw_alert_banner(rendered_frame, fall_count)

            # Resize output if requested.
            if args.width:
                rendered_frame = resize_by_width(rendered_frame, args.width)

            if args.output_video:
                if writer is None:
                    os.makedirs(os.path.dirname(os.path.abspath(args.output_video)), exist_ok=True)
                    height, width = rendered_frame.shape[:2]
                    writer = cv2.VideoWriter(
                        args.output_video, cv2.VideoWriter_fourcc(*"mp4v"),
                        fps, (width, height)
                    )
                    if not writer.isOpened():
                        raise RuntimeError(f"Cannot open video writer: {args.output_video}")
                writer.write(rendered_frame)
                frames_written += 1

            if not args.no_display:
                cv2.imshow(window_title, rendered_frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
    finally:
        # Release resources
        cap.release()
        if writer is not None:
            writer.release()
        if not args.no_display:
            cv2.destroyAllWindows()
            if is_mac:
                cv2.waitKey(1)
        print("Resources released.")

    if args.output_video:
        if frames_written == 0:
            raise RuntimeError("No video frames were written.")
        print(f"Saved {frames_written} frames to {args.output_video}")


if __name__ == '__main__':
    main()
