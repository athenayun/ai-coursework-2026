import os
import platform
import sys
import argparse
import math
from collections import deque

# 針對 macOS Apple Silicon (MPS)：若遇到不支援的算子自動回退到 CPU，避免程式崩潰
os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"

import cv2
import torch
from ultralytics import YOLO

# COCO 17 關鍵點英文名稱對照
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

COLOR_NORMAL = (0, 200, 0)    # 綠色 (BGR)
COLOR_FALL = (0, 0, 255)      # 紅色 (BGR)


def parse_arguments():
    """解析命令列參數"""
    parser = argparse.ArgumentParser(description="YOLOv8 Pose Estimation + Fall Detection (Webcam / Video)")
    parser.add_argument(
        '-m', '--weights',
        type=str,
        default='yolov8n-pose.pt',
        help='指定 Pose 模型權重檔路徑 (例如: yolov8n-pose.pt 或 yolov8s-pose.pt)'
    )
    parser.add_argument(
        '-f', '--file',
        type=str,
        default=None,
        help='指定輸入的影片檔路徑或攝影機編號 (例如: test.mp4 或 0)。若未指定則預設開啟攝影機 0。'
    )
    parser.add_argument(
        '-w', '--width',
        type=int,
        default=None,
        help='指定顯示畫面的寬度 (像素)，高度將自動等比例縮放 (例如: 800)'
    )
    parser.add_argument(
        '--no-labels',
        action='store_true',
        help='若加上此參數，則不在畫面上顯示各關鍵點數字與英文名稱'
    )
    # ---- 跌倒偵測參數 ----
    parser.add_argument(
        '--angle-thresh',
        type=float,
        default=60.0,
        help='軀幹(肩膀中點→髖部中點)與垂直線夾角超過此角度視為躺下 (預設 60 度)'
    )
    parser.add_argument(
        '--ratio-thresh',
        type=float,
        default=1.2,
        help='人體框 寬/高 超過此比值視為躺下 (預設 1.2)'
    )
    parser.add_argument(
        '--confirm-frames',
        type=int,
        default=6,
        help='連續幾個畫面都判定為躺下才確認為跌倒，避免誤判 (預設 6)'
    )
    parser.add_argument(
        '--recover-frames',
        type=int,
        default=15,
        help='連續幾個畫面都不是躺下姿態才解除跌倒警示 (預設 15)'
    )
    return parser.parse_args()


def get_device():
    """自動判斷最佳硬體加速裝置"""
    if torch.cuda.is_available():
        device = 'cuda'
        print("使用中裝置: NVIDIA CUDA (GPU)")
    elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
        device = 'mps'
        print("使用中裝置: Apple Silicon MPS (Mac GPU)")
    else:
        device = 'cpu'
        print("警告：未偵測到硬體加速，將會使用 CPU 執行（速度會比較慢）。")
    return device


def resize_by_width(frame, target_width):
    """依據指定寬度進行等比例縮放"""
    h, w = frame.shape[:2]
    if w == target_width:
        return frame
    scale = target_width / float(w)
    target_height = int(h * scale)
    interpolation = cv2.INTER_AREA if scale < 1.0 else cv2.INTER_LINEAR
    return cv2.resize(frame, (target_width, target_height), interpolation=interpolation)


def draw_keypoint_labels(frame, result, conf_threshold=0.35):
    """在畫面上標示每個偵測到的肢體關鍵點「編號 + 英文部位名稱」"""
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
# 跌倒偵測
# ----------------------------------------------------------------------
class FallDetector:
    """
    以「姿態 + 時間」判斷跌倒：
      1. 躺下姿態 (lying)：
           - 軀幹角度：肩膀中點→髖部中點 與垂直線夾角 > angle_thresh
           - 或人體框 寬/高 > ratio_thresh
      2. 快速下墜 (rapid drop)：短時間內人體中心點下降幅度 > 身高比例門檻
      0. 前提：必須看到腳 (左/右腳踝至少一個)，否則不會新判定為跌倒。
      3. 確認：連續 confirm_frames 個畫面為躺下；若曾偵測到快速下墜，
         則只需一半的畫面數即確認（反應更快）。
      4. 解除：連續 recover_frames 個畫面不是躺下姿態才解除警示。
    每個人以 tracker ID 分開記錄狀態，支援多人。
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
                "cy_hist": deque(maxlen=10),   # 人體中心 y 歷史
                "h_hist": deque(maxlen=10),    # 人體框高度歷史 (站立時較可靠)
                "lying_cnt": 0,
                "upright_cnt": 0,
                "drop_flag_ttl": 0,
                "fallen": False,
            }
        return self.states[tid]

    def _feet_visible(self, kpts, confs):
        """左右腳踝 (15, 16) 至少有一個被偵測到且信心度足夠才算看到腳"""
        if kpts is None or confs is None:
            return False
        for i in (15, 16):
            if confs[i] >= self.kpt_conf and (kpts[i][0] > 1 or kpts[i][1] > 1):
                return True
        return False

    def _torso_angle(self, kpts, confs):
        """回傳軀幹與垂直線夾角 (0=直立, 90=水平)；關鍵點不足時回傳 None"""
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
        # 與垂直線的夾角：atan2(|dx|, |dy|)
        return math.degrees(math.atan2(abs(dx), abs(dy)))

    def update(self, tid, box_xyxy, kpts, confs):
        """
        更新單一個人的狀態，回傳 (is_fallen, info_dict)
        box_xyxy: (x1, y1, x2, y2)；kpts: (17,2)；confs: (17,)
        """
        st = self._get_state(tid)
        x1, y1, x2, y2 = box_xyxy
        w, h = max(x2 - x1, 1.0), max(y2 - y1, 1.0)
        cy = (y1 + y2) / 2.0
        ratio = w / h

        # --- 必須看到腳 (腳踝) 才能判定跌倒 ---
        feet_visible = self._feet_visible(kpts, confs)

        # --- 躺下判定 ---
        angle = self._torso_angle(kpts, confs) if kpts is not None else None
        lying_by_angle = angle is not None and angle > self.angle_thresh
        lying_by_ratio = ratio > self.ratio_thresh
        if angle is not None:
            # 有軀幹資訊時，要求角度與框比例其一成立，但若角度明顯直立則不採信比例
            is_lying = lying_by_angle or (lying_by_ratio and angle > 40.0)
        else:
            is_lying = lying_by_ratio

        # --- 快速下墜判定 ---
        # 站立時的參考身高：歷史中最大的框高
        if not is_lying:
            st["h_hist"].append(h)
        ref_h = max(st["h_hist"]) if st["h_hist"] else h
        rapid_drop = False
        if len(st["cy_hist"]) >= 4:
            drop = cy - st["cy_hist"][0]  # y 往下為正
            if drop / ref_h > 0.35:
                rapid_drop = True
        st["cy_hist"].append(cy)
        if rapid_drop:
            st["drop_flag_ttl"] = 20
        elif st["drop_flag_ttl"] > 0:
            st["drop_flag_ttl"] -= 1

        # --- 計數與狀態 ---
        if not feet_visible:
            # 看不到腳：不能新判定為跌倒。
            # 已處於跌倒狀態則維持不變 (不累計解除計數)；否則歸零重新計算。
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
        """移除已離開畫面的 ID，避免狀態表無限成長"""
        for tid in list(self.states.keys()):
            if tid not in active_ids:
                del self.states[tid]


def draw_person_box(frame, box_xyxy, is_fallen, tid, info):
    """依狀態畫人體框：跌倒=紅色粗框 + FALL DETECTED，正常=綠色細框"""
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
    """畫面上方顯示紅色警示列"""
    h, w = frame.shape[:2]
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, 44), COLOR_FALL, -1)
    frame = cv2.addWeighted(overlay, 0.6, frame, 0.4, 0)
    cv2.putText(frame, f"WARNING: FALL DETECTED ({fall_count})", (12, 31),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2, cv2.LINE_AA)
    return frame


def open_camera(cam_index, is_mac):
    """開啟指定編號的網路攝影機"""
    if is_mac:
        return cv2.VideoCapture(cam_index, cv2.CAP_AVFOUNDATION)
    if platform.system() == 'Windows':
        cap = cv2.VideoCapture(cam_index, cv2.CAP_DSHOW)
        if cap.isOpened():
            return cap
        cap.release()
    return cv2.VideoCapture(cam_index)


def main():
    # 1. 取得命令列參數
    args = parse_arguments()

    if args.width is not None and args.width <= 0:
        print("錯誤：-w / --width 必須為大於 0 的整數。")
        sys.exit(1)

    # 2. 取得硬體裝置
    device = get_device()

    # 3. 載入 YOLOv8 Pose 模型（若本地沒有，會自動從網路下載）
    print(f"正在載入肢體偵測模型: {args.weights} ...")
    try:
        model = YOLO(args.weights)
    except Exception as e:
        print(f"載入模型失敗: {e}")
        sys.exit(1)

    # 4. 決定視訊來源（攝影機編號 或 MP4 檔案）
    is_mac = platform.system() == 'Darwin'
    is_camera = False

    if args.file is None:
        is_camera = True
        cap = open_camera(0, is_mac)
        window_title = "YOLOv8 Pose Fall Detection"
        source_desc = "攝影機 (0)"
    elif args.file.isdigit():
        is_camera = True
        cam_idx = int(args.file)
        cap = open_camera(cam_idx, is_mac)
        window_title = f"YOLOv8 Pose Fall Detection ({cam_idx})"
        source_desc = f"攝影機 ({cam_idx})"
    else:
        if not os.path.exists(args.file):
            print(f"錯誤：找不到指定的影片檔案 '{args.file}'")
            sys.exit(1)
        cap = cv2.VideoCapture(args.file)
        window_title = f"YOLOv8 Pose Fall Detection - {os.path.basename(args.file)}"
        source_desc = f"影片檔案 ({args.file})"

    if not cap.isOpened():
        print(f"錯誤：無法開啟{source_desc}。")
        if is_camera:
            print("提示：請確認鏡頭未被其他應用程式佔用，且系統隱私權設定已允許相機存取。")
        sys.exit(1)

    print(f"已成功開啟{source_desc}，進行跌倒偵測中，按 'q' 鍵即可退出程式。")

    detector = FallDetector(
        angle_thresh=args.angle_thresh,
        ratio_thresh=args.ratio_thresh,
        confirm_frames=args.confirm_frames,
        recover_frames=args.recover_frames,
    )
    already_alerted = set()  # 已在終端機印出警示的 ID，避免洗版

    # 5. 偵測主迴圈
    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                if not is_camera:
                    print("影片播放完畢。")
                else:
                    print("無法讀取視訊畫面。")
                break

            # 使用 track 以取得每個人的固定 ID（用於逐人追蹤跌倒狀態）
            results = model.track(frame, persist=True, device=device, verbose=False)
            result = results[0]

            # 只畫骨架與關鍵點，人體框改由我們自己依狀態上色
            rendered_frame = result.plot(boxes=False, labels=False, conf=False)

            fall_count = 0
            active_ids = set()

            boxes = result.boxes
            kpt_obj = result.keypoints
            if boxes is not None and len(boxes) > 0:
                xyxy = boxes.xyxy.cpu().numpy()
                ids = boxes.id.int().cpu().tolist() if boxes.id is not None else list(range(len(xyxy)))
                kpts_xy = kpt_obj.xy.cpu().numpy() if kpt_obj is not None and kpt_obj.xy is not None else None
                kpts_cf = kpt_obj.conf.cpu().numpy() if kpt_obj is not None and kpt_obj.conf is not None else None

                for i, box in enumerate(xyxy):
                    tid = ids[i]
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
                            print(f"[警告] 偵測到跌倒！(ID {tid})")
                            already_alerted.add(tid)
                    else:
                        already_alerted.discard(tid)

            detector.cleanup(active_ids)
            already_alerted &= active_ids

            # 在各個關鍵點旁加上「編號 + 英文部位名稱」
            if not args.no_labels:
                rendered_frame = draw_keypoint_labels(rendered_frame, result, conf_threshold=0.35)

            # 有人跌倒 → 畫面上方紅色警示列
            if fall_count > 0:
                rendered_frame = draw_alert_banner(rendered_frame, fall_count)

            # 若有指定 -w，則依寬度等比例縮放
            if args.width:
                rendered_frame = resize_by_width(rendered_frame, args.width)

            cv2.imshow(window_title, rendered_frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        # 6. 釋放資源
        cap.release()
        cv2.destroyAllWindows()
        if is_mac:
            cv2.waitKey(1)
        print("程式已正常關閉，資源已釋放。")


if __name__ == '__main__':
    main()
