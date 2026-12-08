import os
import platform
import sys
import argparse
import cv2
import mediapipe as mp


def parse_arguments():
    """解析命令列參數"""
    parser = argparse.ArgumentParser(description="MediaPipe Real-Time Face Landmark Detection (Webcam / Video)")
    parser.add_argument(
        '-n', '--num_faces',
        type=int,
        default=1,
        help='同時偵測的最大人臉數量 (預設為 1)'
    )
    parser.add_argument(
        '--refine',
        action='store_true',
        help='是否啟用虹膜與嘴唇細節強化偵測 (478點)'
    )
    parser.add_argument(
        '-f', '--file',
        type=str,
        default=None,
        help='指定輸入的影片檔案路徑 (例如: test.mp4)，若不指定則預設使用攝影機'
    )
    parser.add_argument(
        '-w', '--width',
        type=int,
        default=None,
        help='指定顯示畫面的寬度 (像素)，高度將自動等比例縮放 (例如: 800)'
    )
    return parser.parse_args()


def resize_by_width(frame, target_width):
    """依據指定寬度進行等比例縮放"""
    h, w = frame.shape[:2]
    if w == target_width:
        return frame
    scale = target_width / float(w)
    target_height = int(h * scale)
    interpolation = cv2.INTER_AREA if scale < 1.0 else cv2.INTER_LINEAR
    return cv2.resize(frame, (target_width, target_height), interpolation=interpolation)


def main():
    # 1. 取得命令列參數
    args = parse_arguments()

    if args.width is not None and args.width <= 0:
        print("錯誤：-w / --width 必須為大於 0 的整數。")
        sys.exit(1)

    # 2. 初始化 MediaPipe Face Mesh 模組與繪圖工具
    mp_face_mesh = mp.solutions.face_mesh
    mp_drawing = mp.solutions.drawing_utils
    mp_drawing_styles = mp.solutions.drawing_styles

    # 設定繪製關鍵點的樣式（縮小圓點半徑以免遮擋五官）
    drawing_spec = mp_drawing.DrawingSpec(thickness=1, circle_radius=1, color=(0, 255, 0))

    # 3. 決定視訊來源（影片檔案 或 攝影機）
    is_mac = platform.system() == 'Darwin'

    if args.file:
        if not os.path.exists(args.file):
            print(f"錯誤：找不到指定的影片檔案 '{args.file}'")
            sys.exit(1)
        cap = cv2.VideoCapture(args.file)
        window_title = f"MediaPipe Face Landmark - {os.path.basename(args.file)}"
        source_desc = f"影片檔案 ({args.file})"
    else:
        # macOS 指定 AVFoundation 後端可避免攝影機開啟失敗
        if is_mac:
            cap = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)
        else:
            cap = cv2.VideoCapture(0)
        window_title = "MediaPipe Face Landmark Detection"
        source_desc = "攝影機"

    if not cap.isOpened():
        print(f"錯誤：無法開啟{source_desc}。")
        if is_mac and not args.file:
            print("提示：請確認已在 macOS「系統設定 > 隱私權與安全性 > 相機」中允許終端機或 IDE 存取相機。")
        sys.exit(1)

    print(f"已成功開啟{source_desc}（最大偵測人臉數: {args.num_faces}），按 'q' 鍵即可退出程式。")

    # 4. 啟動 FaceMesh 進行推論
    with mp_face_mesh.FaceMesh(
        max_num_faces=args.num_faces,
        refine_landmarks=args.refine,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    ) as face_mesh:

        try:
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    if args.file:
                        print("影片播放完畢。")
                    else:
                        print("無法讀取視訊畫面。")
                    break

                # 僅在使用攝影機時水平翻轉畫面（鏡像效果）
                if not args.file:
                    frame = cv2.flip(frame, 1)

                # OpenCV 預設為 BGR，MediaPipe 需要 RGB 格式
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                # 為了提升效能，將影像標記為不可寫入（Pass by reference）
                rgb_frame.flags.writeable = False
                results = face_mesh.process(rgb_frame)
                rgb_frame.flags.writeable = True

                # 若有偵測到人臉關鍵點，則進行繪製
                if results.multi_face_landmarks:
                    for face_landmarks in results.multi_face_landmarks:
                        # 繪製臉部網格線 (Tesselation)
                        mp_drawing.draw_landmarks(
                            image=frame,
                            landmark_list=face_landmarks,
                            connections=mp_face_mesh.FACEMESH_TESSELATION,
                            landmark_drawing_spec=None,
                            connection_drawing_spec=mp_drawing_styles.get_default_face_mesh_tesselation_style()
                        )
                        # 繪製五官輪廓線（眼睛、眉毛、嘴唇、臉緣）
                        mp_drawing.draw_landmarks(
                            image=frame,
                            landmark_list=face_landmarks,
                            connections=mp_face_mesh.FACEMESH_CONTOURS,
                            landmark_drawing_spec=drawing_spec,
                            connection_drawing_spec=mp_drawing_styles.get_default_face_mesh_contours_style()
                        )
                        # 若開啟 --refine，額外繪製眼球虹膜定位框
                        if args.refine:
                            mp_drawing.draw_landmarks(
                                image=frame,
                                landmark_list=face_landmarks,
                                connections=mp_face_mesh.FACEMESH_IRISES,
                                landmark_drawing_spec=None,
                                connection_drawing_spec=mp_drawing_styles.get_default_face_mesh_iris_connections_style()
                            )

                # 若有指定 -w，則依寬度等比例縮放顯示畫面
                if args.width:
                    frame = resize_by_width(frame, args.width)

                # 顯示畫面
                cv2.imshow(window_title, frame)

                # 影片檔案播放時加入適當延遲，即時攝影機 1ms 即可
                wait_time = 1 if args.file is None else 25
                if cv2.waitKey(wait_time) & 0xFF == ord('q'):
                    break
        finally:
            # 5. 釋放資源
            cap.release()
            cv2.destroyAllWindows()
            # macOS 上額外呼叫一次 waitKey，避免視窗關閉時殘留或卡住
            if is_mac:
                cv2.waitKey(1)
            print("程式已正常關閉，資源已釋放。")


if __name__ == '__main__':
    main()