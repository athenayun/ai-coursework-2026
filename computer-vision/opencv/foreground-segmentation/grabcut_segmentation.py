import argparse
from pathlib import Path
import cv2
import numpy as np


def segment(image, rect, iterations=5):
    mask = np.zeros(image.shape[:2], np.uint8)
    bg = np.zeros((1, 65), np.float64)
    fg = np.zeros((1, 65), np.float64)
    cv2.grabCut(image, mask, rect, bg, fg, iterations, cv2.GC_INIT_WITH_RECT)
    binary = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    kernel = np.ones((5, 5), np.uint8)
    binary = cv2.morphologyEx(binary, cv2.MORPH_OPEN, kernel)
    binary = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel, iterations=2)
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    annotated = image.copy()
    x, y, w, h = rect
    cv2.rectangle(annotated, (x, y), (x+w, y+h), (0,255,0), 2)
    for contour in contours:
        if cv2.contourArea(contour) >= 100:
            polygon = cv2.approxPolyDP(contour, 0.01 * cv2.arcLength(contour, True), True)
            cv2.drawContours(annotated, [polygon], -1, (0,0,255), 2)
    foreground = cv2.cvtColor(image, cv2.COLOR_BGR2BGRA)
    foreground[:,:,3] = binary
    foreground[binary == 0] = 0
    return annotated, binary, foreground


def main():
    parser = argparse.ArgumentParser(description='Interactive GrabCut foreground segmentation')
    parser.add_argument('-f', '--file', required=True, type=Path)
    parser.add_argument('--iterations', type=int, default=5)
    parser.add_argument('--output-dir', type=Path, default=Path('screenshots'))
    parser.add_argument('--prefix', default=None)
    args = parser.parse_args()
    if args.iterations < 1:
        parser.error('Iterations must be positive.')
    image = cv2.imread(str(args.file))
    if image is None:
        parser.error(f'Cannot read {args.file}')
    prefix = args.prefix or args.file.stem
    print('Drag a rectangle around the object. Press Enter or Space to confirm; C cancels selection.')
    try:
        while True:
            rect = tuple(map(int, cv2.selectROI('Select ROI', image, showCrosshair=True)))
            x,y,w,h = rect
            if w == 0 or h == 0:
                break
            if w*h >= image.shape[0]*image.shape[1]:
                print('Leave some background outside the rectangle.'); continue
            try:
                results = segment(image, rect, args.iterations)
            except cv2.error as exc:
                print(f'Segmentation failed: {exc}'); continue
            for name, result in zip(('Contour','Mask','Foreground'), results):
                cv2.imshow(name, result if name != 'Foreground' else cv2.cvtColor(result, cv2.COLOR_BGRA2BGR))
            print('S: save results | R: select a new ROI | Q or Esc: quit')
            while True:
                key = cv2.waitKey(0) & 255
                if key == ord('s'):
                    args.output_dir.mkdir(parents=True, exist_ok=True)
                    for suffix, result in zip(('contour','mask','foreground'), results):
                        path = args.output_dir / f'{prefix}_{suffix}.png'
                        print(f'Saved {path}' if cv2.imwrite(str(path), result) else f'Failed to save {path}')
                elif key == ord('r'):
                    cv2.destroyAllWindows(); break
                elif key in (27, ord('q')):
                    return
    finally:
        cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
