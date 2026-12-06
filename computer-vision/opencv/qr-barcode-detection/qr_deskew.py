import cv2
import numpy as np
import argparse

def get_deskew_angle(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gradX = cv2.Sobel(gray, ddepth=cv2.CV_32F, dx=1, dy=0, ksize=-1)
    gradY = cv2.Sobel(gray, ddepth=cv2.CV_32F, dx=0, dy=1, ksize=-1)
    gradient = cv2.subtract(gradX, gradY)
    gradient = cv2.convertScaleAbs(gradient)
    blurred = cv2.blur(gradient, (9, 9))
    _, thresh = cv2.threshold(blurred, 225, 255, cv2.THRESH_BINARY)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (21, 7))
    closed = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
    closed = cv2.erode(closed, None, iterations=4)
    closed = cv2.dilate(closed, None, iterations=4)
    contours, _ = cv2.findContours(closed.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return 0.0
    c = max(contours, key=cv2.contourArea)
    rect = cv2.minAreaRect(c)
    angle = rect[-1]
    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle
    return angle

def rotate_bound(image, angle):
    (h, w) = image.shape[:2]
    (cX, cY) = (w // 2, h // 2)
    M = cv2.getRotationMatrix2D((cX, cY), -angle, 1.0)
    cos = np.abs(M[0, 0])
    sin = np.abs(M[0, 1])
    nW = int((h * sin) + (w * cos))
    nH = int((h * cos) + (w * sin))
    M[0, 2] += (nW / 2) - cX
    M[1, 2] += (nH / 2) - cY
    
    # 🚀 關鍵修正：將旋轉後產生的空白處填補為「純白色 (255,255,255)」
    # 確保 QR Code 周圍擁有解碼必須的「Quiet Zone (靜止區)」
    return cv2.warpAffine(image, M, (nW, nH), flags=cv2.INTER_CUBIC, 
                          borderMode=cv2.BORDER_CONSTANT, borderValue=(255, 255, 255))

def detect_and_decode_qr(image_path):
    original_img = cv2.imread(image_path)
    if original_img is None:
        print("❌ 錯誤：無法讀取影像！請檢查檔案路徑。")
        return

    print("🔄 正在分析影像傾斜角度...")
    angle = get_deskew_angle(original_img)
    print(f"📐 偵測到傾斜角度：{angle:.2f} 度")

    # 執行轉正 (自帶白底)
    aligned_img = rotate_bound(original_img, angle)

    print("🔍 正在準備多種預處理版本，交由 OpenCV 引擎解碼...")
    
    # 🚀 強化處理：建立多種影像版本來突破 OpenCV 辨識極限
    gray = cv2.cvtColor(aligned_img, cv2.COLOR_BGR2GRAY)
    
    # 1. CLAHE (限制對比度自適應直方圖均衡化)：專治光線不均勻、反光
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
    gray_clahe = clahe.apply(gray)
    
    # 2. 自適應二值化：將圖片變成絕對的黑與白
    thresh = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 21, 2)

    # 將這些版本排成清單，輪流給解碼器嘗試
    images_to_try = [
        ("原圖 (轉正後)", aligned_img),
        ("灰階圖", gray),
        ("高對比圖 (CLAHE)", gray_clahe),
        ("二值化圖", thresh)
    ]

    qr_decoder = cv2.QRCodeDetector()
    data, bbox = None, None
    successful_mode = ""

    # 自動闖關：只要其中一張解碼成功就跳出迴圈
    for mode_name, test_img in images_to_try:
        data, bbox, _ = qr_decoder.detectAndDecode(test_img)
        if data:
            successful_mode = mode_name
            break

    if data:
        print("=====================================")
        print(f"🎉 解碼成功！(使用版本：{successful_mode})")
        print(f"✅ 類型：QR Code")
        print(f"📝 內容：{data}")
        print("=====================================")
        
        # 畫框與寫字 (畫在原本彩色的轉正圖上)
        if bbox is not None:
            for i in range(len(bbox[0])):
                pt1 = tuple(map(int, bbox[0][i]))
                pt2 = tuple(map(int, bbox[0][(i+1) % 4]))
                cv2.line(aligned_img, pt1, pt2, color=(0, 0, 255), thickness=4)
            
            cv2.putText(aligned_img, data, (int(bbox[0][0][0]), int(bbox[0][0][1]) - 10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
    else:
        print("⚠️ 嘗試了 4 種不同強度的影像預處理，OpenCV 依然無法辨識此 QR Code。")
        print("💡 建議：可能是 QR Code 破損太嚴重，或解析度實在太低。")

    # 縮放顯示防爆框
    max_h = 800
    h, w = original_img.shape[:2]
    original_resized = cv2.resize(original_img, (int(w * (max_h/h)), max_h)) if h > max_h else original_img.copy()

    h_a, w_a = aligned_img.shape[:2]
    aligned_resized = cv2.resize(aligned_img, (int(w_a * (max_h/h_a)), max_h)) if h_a > max_h else aligned_img.copy()

    cv2.imshow("1. Original Image", original_resized)
    cv2.imshow(f"2. Decoded Result", aligned_resized)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='照片轉正與 OpenCV 強化版 QR Code 辨識')
    parser.add_argument('-i', '--image', required=True, help='輸入照片的路徑')
    args = parser.parse_args()
    detect_and_decode_qr(args.image)