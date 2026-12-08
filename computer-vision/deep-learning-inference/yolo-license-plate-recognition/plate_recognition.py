"""License plate localization with YOLO and recognition with FastPlateOCR."""
import argparse
import collections
import os
import re
from pathlib import Path

os.environ.setdefault('PYTORCH_ENABLE_MPS_FALLBACK', '1')
import cv2
import torch
import onnxruntime as ort
from ultralytics import YOLO
from fast_plate_ocr import LicensePlateRecognizer


def parse_arguments():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('-w', '--weights', type=Path, default=Path('license_plate_detector.pt'))
    p.add_argument('-f', '--file', type=Path)
    p.add_argument('-s', '--scale', type=int, default=640)
    p.add_argument('--device', choices=['auto', 'cpu', 'cuda', 'mps'], default='auto')
    p.add_argument('--camera', type=int, default=0)
    p.add_argument('--output-video', type=Path)
    p.add_argument('--output-image', type=Path)
    p.add_argument('--no-display', action='store_true')
    a = p.parse_args()
    if a.scale <= 0 or not a.weights.is_file():
        p.error('Scale must be positive and a compatible plate checkpoint must exist.')
    if a.file and not a.file.is_file():
        p.error(f'Input not found: {a.file}')
    if a.file and any(out and out.resolve() == a.file.resolve() for out in (a.output_image, a.output_video)):
        p.error('Output must not overwrite input.')
    return a


def extract_text(result):
    if isinstance(result, (list, tuple)):
        return extract_text(result[0]) if len(result) else ''
    if isinstance(result, dict):
        return extract_text(result.get('text', result.get('plate', '')))
    for attr in ('text', 'plate'):
        if hasattr(result, attr):
            return extract_text(getattr(result, attr))
    if isinstance(result, str):
        return re.sub(r'[^A-Z0-9-]', '', result.upper())
    return ''


def annotate(frame, args, detector, ocr, device, counts, still=False):
    h, w = frame.shape[:2]
    if w > args.scale:
        frame = cv2.resize(frame, (args.scale, max(1, round(h * args.scale / w))))
    h, w = frame.shape[:2]
    source = frame.copy()
    seen = set()
    for det in detector(source, imgsz=args.scale, conf=0.5, device=device, verbose=False):
        for box in det.boxes:
            confidence = float(box.conf[0])
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            px, py = int((x2-x1)*.05), int((y2-y1)*.05)
            crop = source[max(0,y1-py):min(h,y2+py), max(0,x1-px):min(w,x2+px)]
            if not crop.size:
                continue
            label = f'Plate ({confidence:.2f})'
            try:
                plate = extract_text(ocr.run(crop))
            except Exception as exc:
                raise RuntimeError('OCR inference failed; check FastPlateOCR compatibility.') from exc
            if 3 <= len(plate) <= 15:
                if plate not in seen:
                    counts[plate] += 1
                    seen.add(plate)
                label = plate if still or counts[plate] >= 2 else 'Detecting...'
            cv2.rectangle(frame, (x1,y1), (x2,y2), (0,255,0), 2)
            cv2.putText(frame, label, (max(0,x1), max(20,y1-10)), cv2.FONT_HERSHEY_SIMPLEX, .65, (0,0,255), 2)
    return frame


def main():
    args = parse_arguments()
    device = args.device
    if device == 'auto':
        device = 'cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
    providers = ['CPUExecutionProvider']
    if device == 'mps' and 'CoreMLExecutionProvider' in ort.get_available_providers():
        providers.insert(0, 'CoreMLExecutionProvider')
    print(f'YOLO device: {device}; OCR providers: {providers}')
    detector = YOLO(str(args.weights))
    ocr = LicensePlateRecognizer('cct-xs-v1-global-model', providers=providers)
    counts = collections.Counter()
    if args.file and args.file.suffix.lower() in {'.jpg','.jpeg','.png','.bmp','.webp','.tif','.tiff'}:
        if args.output_video:
            raise ValueError('Use --output-image for still images.')
        frame = cv2.imread(str(args.file))
        if frame is None:
            raise RuntimeError('Cannot read image.')
        frame = annotate(frame,args,detector,ocr,device,counts,still=True)
        if args.output_image:
            args.output_image.parent.mkdir(parents=True, exist_ok=True)
            if not cv2.imwrite(str(args.output_image),frame):
                raise RuntimeError('Cannot write image.')
        if not args.no_display:
            cv2.imshow('License Plate Recognition',frame)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
        return
    if args.output_image:
        raise ValueError('Use --output-video for video or webcam.')
    cap = cv2.VideoCapture(str(args.file) if args.file else args.camera)
    writer = None
    frames = 0
    try:
        if not cap.isOpened():
            raise RuntimeError('Cannot open video or camera.')
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not 0 < fps < 240:
            fps = 30.0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame = annotate(frame,args,detector,ocr,device,counts)
            if args.output_video:
                if writer is None:
                    args.output_video.parent.mkdir(parents=True, exist_ok=True)
                    h,w = frame.shape[:2]
                    writer = cv2.VideoWriter(str(args.output_video),cv2.VideoWriter_fourcc(*'mp4v'),fps,(w,h))
                    if not writer.isOpened():
                        raise RuntimeError('Cannot open video writer.')
                writer.write(frame)
            frames += 1
            if not args.no_display:
                cv2.imshow('License Plate Recognition',frame)
                if cv2.waitKey(1) & 0xff in (ord('q'),27):
                    break
    finally:
        cap.release()
        if writer is not None:
            writer.release()
        if not args.no_display:
            cv2.destroyAllWindows()
    if not frames:
        raise RuntimeError('No frames processed.')
    print(f'Processed {frames} frames.')


if __name__ == '__main__':
    main()
