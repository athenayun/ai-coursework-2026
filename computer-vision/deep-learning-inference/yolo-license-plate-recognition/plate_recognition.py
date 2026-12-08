import argparse
import re
import cv2
import torch
import collections
from ultralytics import YOLO
from fast_plate_ocr import LicensePlateRecognizer


def parse_arguments():
    parser = argparse.ArgumentParser(description="YOLO + FastPlateOCR LPR (Cross-Platform)")
    parser.add_argument('-w', '--weights', type=str, default='license_plate_detector.pt', help='YOLO 車牌框權重檔')
    parser.add_argument('-f', '--file', type=str, default=None, help='影片或圖片路徑')
    parser.add_argument('-s', '--scale', type=int, default=640, help='影像縮放寬度 (預設: 640)')
    return parser.parse_args()


def main():
    args = parse_arguments()
    
    # 動態判斷運算裝置
    if torch.cuda.is_available():
        # NVIDIA 顯示卡環境
        device = 'cuda:0'
        # 為了避開 ONNX Runtime 缺少 CUDA 13 dll 的報錯，OCR 強制使用 CPU
        onnx_providers = ['CPUExecutionProvider']
    elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
        # Mac 晶片環境 (M1/M2/M3...)
        device = 'mps'
        # Mac 環境下 OCR 可使用 CoreML 硬體加速
        onnx_providers = ['CoreMLExecutionProvider', 'CPUExecutionProvider']
    else:
        # 無 GPU 環境
        device = 'cpu'
        onnx_providers = ['CPUExecutionProvider']
        
    print(f"YOLO 運算裝置: {device}")
    print(f"OCR 運算引擎: {onnx_providers[0]}")

    # 載入 YOLO 車牌偵測模型
    plate_detector = YOLO(args.weights)

    # 初始化車牌辨識模型
    plate_ocr = LicensePlateRecognizer(
        'cct-xs-v1-global-model',
        providers=onnx_providers
    )

    cap = cv2.VideoCapture(args.file if args.file else 0)
    if not cap.isOpened():
        print("錯誤：無法開啟影片或攝影機。")
        exit()

    print("啟動完成，按 'q' 鍵離開。")
    
    # 建立一個計數器，用來記錄各車牌被辨識到的次數
    plate_tracker = collections.defaultdict(int)

    try:
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                print("影片播放結束。")
                break

            h, w = frame.shape[:2]
            if w > args.scale:
                new_w = args.scale
                new_h = int(h * (args.scale / w))
                frame = cv2.resize(frame, (new_w, new_h))
            else:
                new_w, new_h = w, h

            # 第一階段：YOLO 高速框出車牌 (套用動態 device)
            # 過濾掉信心度 50% 以下的預測框
            detections = plate_detector(frame, imgsz=args.scale, conf=0.5, device=device, verbose=False)

            for det in detections:
                for box in det.boxes:
                    det_conf = float(box.conf[0])
                    
                    # 雙重保險：如果信心度小於 0.5 (50%)，直接略過
                    if det_conf < 0.5:
                        continue
                        
                    x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())

                    pad_x = int((x2 - x1) * 0.05)
                    pad_y = int((y2 - y1) * 0.05)
                    cx1, cy1 = max(0, x1 - pad_x), max(0, y1 - pad_y)
                    cx2, cy2 = min(new_w, x2 + pad_x), min(new_h, y2 + pad_y)

                    plate_crop = frame[cy1:cy2, cx1:cx2]
                    if plate_crop.size == 0:
                        continue

                    try:
                        # 執行辨識
                        res = plate_ocr.run(plate_crop)
                        
                        raw_text = ""
                        res_str = str(res)
                        
                        # 嘗試精準從字串中抓取 text='...' 或 plate='...' 裡面的值
                        match = re.search(r"(?:text|plate)\s*=\s*['\"]([^'\"]+)['\"]", res_str)
                        if match:
                            raw_text = match.group(1)
                        else:
                            # 備用方案：如果不是字典/物件格式，直接取屬性或字串
                            if hasattr(res, 'text'):
                                raw_text = res.text
                            elif isinstance(res, tuple) or isinstance(res, list):
                                raw_text = res[0]
                            else:
                                raw_text = res_str

                        # 將取得的字串轉大寫，並移除所有非英數字元
                        plate_text = re.sub(r'[^A-Z0-9-]', '', str(raw_text).upper())
                        
                        # 強制剔除因轉型產生的套件類別名稱
                        plate_text = plate_text.replace("PLATEPREDICTION", "").replace("TEXT", "").replace("CONF", "")

                    except Exception as e:
                        plate_text = ""

                    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    
                    label = f"Plate ({det_conf:.2f})"
                    
                    # 確認字串長度是否合理
                    if 3 <= len(plate_text) <= 15:
                        # 將此車牌的辨識次數 +1
                        plate_tracker[plate_text] += 1
                        
                        # 判斷是否已經連續/累積偵測到兩次以上
                        if plate_tracker[plate_text] >= 2:
                            label = plate_text
                        else:
                            # 只有一次的話，畫面上暫時顯示確認中
                            label = f"Detecting..."
                            
                    cv2.putText(frame, label, (x1, max(y1 - 10, 20)),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 0, 255), 2)

            cv2.imshow('LPR System', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("程式已正常關閉，資源已釋放。")


if __name__ == '__main__':
    main()