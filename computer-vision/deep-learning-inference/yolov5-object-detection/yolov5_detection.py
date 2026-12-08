"""YOLOv5 inference experiments for images, videos and webcams."""
import argparse
import csv
import os
import platform
import time
from pathlib import Path

os.environ.setdefault('PYTORCH_ENABLE_MPS_FALLBACK', '1')
import cv2
import torch


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('-m', '--weights', default='yolov5s.pt')
    p.add_argument('-f', '--file', '-i', '--input', dest='file')
    p.add_argument('--camera', type=int, default=0)
    p.add_argument('-w', '--width', type=int, default=800, help='Display/export width, not inference size')
    p.add_argument('--size', type=int, default=640)
    p.add_argument('--conf', type=float, default=.4)
    p.add_argument('--iou', type=float, default=.45)
    p.add_argument('--classes', nargs='+', type=int, help='COCO class IDs')
    p.add_argument('--device', choices=['auto','cpu','mps','cuda'], default='auto')
    p.add_argument('--color', choices=['rgb','bgr'], default='rgb', help='BGR reproduces the original input mismatch')
    p.add_argument('--warmup', type=int, default=3)
    p.add_argument('--repeat', type=int, default=1, help='Timed repetitions for a static image')
    p.add_argument('--max-frames', type=int, default=0)
    p.add_argument('--no-display', action='store_true')
    p.add_argument('--output-image', type=Path)
    p.add_argument('--output-video', type=Path)
    p.add_argument('--csv', type=Path)
    p.add_argument('--hub-repo', default='ultralytics/yolov5', help='Hub repository or local checkout path')
    a = p.parse_args()
    if not (0 <= a.conf <= 1 and 0 <= a.iou <= 1) or min(a.width,a.size,a.repeat)<1 or min(a.warmup,a.max_frames)<0:
        p.error('Invalid threshold, size or iteration count')
    return a


def synchronize(device):
    if device.type == 'mps': torch.mps.synchronize()
    elif device.type == 'cuda': torch.cuda.synchronize(device)


def infer(model, frame, a, device):
    synchronize(device)
    start = time.perf_counter()
    image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB) if a.color == 'rgb' else frame.copy()
    with torch.inference_mode():
        result = model(image, size=a.size)
    predictions = result.xyxy[0].detach().cpu().numpy()
    synchronize(device)
    return predictions, (time.perf_counter()-start)*1000


def render(frame, predictions, names, ms, width):
    out = frame.copy()
    for x1,y1,x2,y2,score,cls in predictions:
        x1,y1,x2,y2 = map(int,(x1,y1,x2,y2))
        label = f'{names[int(cls)]} {score:.2f}'
        cv2.rectangle(out,(x1,y1),(x2,y2),(50,220,70),2)
        cv2.putText(out,label,(x1,max(18,y1-5)),cv2.FONT_HERSHEY_SIMPLEX,.6,(50,220,70),2)
    cv2.putText(out,f'{len(predictions)} detections | {ms:.1f} ms',(10,25),cv2.FONT_HERSHEY_SIMPLEX,.65,(0,220,255),2)
    h,w = out.shape[:2]
    return cv2.resize(out,(width,max(1,round(h*width/w))),interpolation=cv2.INTER_AREA if width<w else cv2.INTER_LINEAR)


def main():
    a = parse_args()
    mps = torch.backends.mps.is_available()
    selected = a.device if a.device != 'auto' else ('cuda' if torch.cuda.is_available() else 'mps' if mps else 'cpu')
    if selected == 'mps' and not mps or selected == 'cuda' and not torch.cuda.is_available():
        raise RuntimeError(f'{selected} is unavailable')
    device = torch.device(selected)
    kwargs = {'source':'local'} if Path(a.hub_repo).is_dir() else {'trust_repo':True}
    if a.weights.endswith('.pt'):
        model = torch.hub.load(a.hub_repo,'custom',path=a.weights,**kwargs)
    else:
        model = torch.hub.load(a.hub_repo,a.weights,pretrained=True,**kwargs)
    model.to(device).eval()
    model.conf, model.iou, model.classes = a.conf,a.iou,a.classes
    print('Actual model device:',next(model.parameters()).device)
    print('MPS CPU fallback enabled:',os.environ['PYTORCH_ENABLE_MPS_FALLBACK'])
    static = bool(a.file and Path(a.file).suffix.lower() in {'.jpg','.jpeg','.png','.bmp','.webp','.tif','.tiff'})
    cap = writer = None
    rows = []
    try:
        if static:
            frame = cv2.imread(a.file)
            if frame is None: raise RuntimeError('Cannot read image')
            fps = 0
        else:
            cap = cv2.VideoCapture(a.file) if a.file else cv2.VideoCapture(a.camera,cv2.CAP_AVFOUNDATION if platform.system()=='Darwin' else cv2.CAP_ANY)
            if not cap.isOpened(): raise RuntimeError('Cannot open input')
            ok,frame = cap.read()
            if not ok: raise RuntimeError('Cannot read first frame')
            fps = cap.get(cv2.CAP_PROP_FPS)
            if not 0 < fps < 240: fps = 25
        for _ in range(a.warmup): infer(model,frame,a,device)
        index = 0
        while True:
            predictions,ms = infer(model,frame,a,device)
            index += 1
            rows.append([index,selected,a.color,a.size,a.conf,a.iou,len(predictions),round(ms,4),';'.join(f'{model.names[int(p[5])]}:{p[4]:.3f}' for p in predictions)])
            out = render(frame,predictions,model.names,ms,a.width)
            if a.output_image and index == 1:
                a.output_image.parent.mkdir(parents=True,exist_ok=True)
                if not cv2.imwrite(str(a.output_image),out): raise RuntimeError('Image export failed')
            if a.output_video and not static:
                if writer is None:
                    a.output_video.parent.mkdir(parents=True,exist_ok=True)
                    writer = cv2.VideoWriter(str(a.output_video),cv2.VideoWriter_fourcc(*'mp4v'),fps,(out.shape[1],out.shape[0]))
                    if not writer.isOpened(): raise RuntimeError('Video export failed')
                writer.write(out)
            if not a.no_display:
                cv2.imshow('YOLOv5 detection',out)
                if cv2.waitKey(0 if static and index==a.repeat else 1)&255 in (ord('q'),27): break
            if static:
                if index>=a.repeat: break
            else:
                if a.max_frames and index>=a.max_frames: break
                ok,frame = cap.read()
                if not ok: break
    finally:
        if cap is not None: cap.release()
        if writer is not None: writer.release()
        if not a.no_display: cv2.destroyAllWindows()
        if a.csv:
            a.csv.parent.mkdir(parents=True,exist_ok=True)
            with a.csv.open('w',newline='') as f:
                w=csv.writer(f); w.writerow(['sample','device','color','size','confidence','iou','detections','latency_ms','predictions']); w.writerows(rows)
        if rows:
            mean=sum(r[7] for r in rows)/len(rows)
            print(f'Samples: {len(rows)} | Mean inference pipeline latency: {mean:.2f} ms | Sequential throughput: {1000/mean:.2f} images/s')


if __name__ == '__main__':
    main()
