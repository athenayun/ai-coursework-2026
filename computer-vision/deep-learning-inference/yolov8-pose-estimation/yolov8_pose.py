"""YOLOv8 pose inference and reproducible visualization experiments."""
import os
os.environ.setdefault('PYTORCH_ENABLE_MPS_FALLBACK', '1')
import argparse
import csv
import time
import platform
from pathlib import Path
import cv2
import torch
from ultralytics import YOLO

KEYPOINT_NAMES = ['Nose','L-Eye','R-Eye','L-Ear','R-Ear','L-Shoulder','R-Shoulder','L-Elbow','R-Elbow','L-Wrist','R-Wrist','L-Hip','R-Hip','L-Knee','R-Knee','L-Ankle','R-Ankle']
EDGES = [(15,13),(13,11),(16,14),(14,12),(11,12),(5,11),(6,12),(5,6),(5,7),(7,9),(6,8),(8,10),(1,2),(0,1),(0,2),(1,3),(2,4),(3,5),(4,6)]

def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('-m','--weights',default='yolov8n-pose.pt')
    p.add_argument('-f','--file','-i','--input')
    p.add_argument('--camera',type=int,default=0)
    p.add_argument('-w','--width',type=int,default=800,help='Display/export width only')
    p.add_argument('--size',type=int,default=640,help='Inference image size')
    p.add_argument('-c','--conf',type=float,default=.25,help='Person detection confidence')
    p.add_argument('--kpt-conf',type=float,default=.5,help='Keypoint drawing threshold')
    p.add_argument('--iou',type=float,default=.45)
    p.add_argument('--device',choices=['auto','cpu','mps','cuda'],default='auto')
    p.add_argument('--labels',action='store_true',help='Draw anatomical keypoint names')
    p.add_argument('--no-boxes',action='store_true')
    p.add_argument('--no-skeleton',action='store_true')
    p.add_argument('--no-display',action='store_true')
    p.add_argument('--output-image',type=Path)
    p.add_argument('--output-video',type=Path)
    p.add_argument('--csv',type=Path,help='Per-keypoint CSV, including hidden points')
    p.add_argument('--metrics-csv',type=Path,help='Per-frame timing and counts')
    p.add_argument('--warmup',type=int,default=3)
    p.add_argument('--repeat',type=int,default=1,help='Timed repetitions for a static image')
    p.add_argument('--max-frames',type=int,default=0)
    a=p.parse_args()
    if min(a.width,a.size,a.repeat)<=0 or min(a.warmup,a.max_frames)<0 or not all(0<=v<=1 for v in (a.conf,a.kpt_conf,a.iou)):
        p.error('Invalid dimensions, counts or thresholds')
    return a

def sync(device):
    if device=='mps': torch.mps.synchronize()
    elif device=='cuda': torch.cuda.synchronize()

def render(frame, boxes, points, a):
    h,w=frame.shape[:2]; scale=a.width/w
    out=cv2.resize(frame,(a.width,max(1,round(h*scale))))
    def xy(x,y): return round(x*scale),round(y*scale)
    for box,person in zip(boxes,points):
        if not a.no_boxes:
            x1,y1,x2,y2,score=box
            cv2.rectangle(out,xy(x1,y1),xy(x2,y2),(80,200,80),2)
            cv2.putText(out,f'person {score:.2f}',xy(x1,max(12/scale,y1)),cv2.FONT_HERSHEY_SIMPLEX,.45,(80,200,80),1,cv2.LINE_AA)
        valid=[c>=a.kpt_conf and (x!=0 or y!=0) for x,y,c in person]
        if not a.no_skeleton:
            for i,j in EDGES:
                if valid[i] and valid[j]: cv2.line(out,xy(*person[i,:2]),xy(*person[j,:2]),(255,180,40),2,cv2.LINE_AA)
        for i,(x,y,c) in enumerate(person):
            if not valid[i]: continue
            pos=xy(x,y); cv2.circle(out,pos,3,(0,220,255),-1)
            if a.labels:
                label=f'{i}:{KEYPOINT_NAMES[i]}'
                for color,thickness in [((0,0,0),3),((0,255,255),1)]:
                    cv2.putText(out,label,(pos[0]+4,pos[1]-4),cv2.FONT_HERSHEY_SIMPLEX,.35,color,thickness,cv2.LINE_AA)
    return out

def main():
    a=parse_args(); device=a.device
    if device=='auto': device='cuda' if torch.cuda.is_available() else 'mps' if torch.backends.mps.is_available() else 'cpu'
    if (device=='cuda' and not torch.cuda.is_available()) or (device=='mps' and not torch.backends.mps.is_available()): raise RuntimeError(f'{device} unavailable')
    model=YOLO(a.weights)
    if model.task!='pose': raise ValueError('Pose model weights required')
    image=None; cap=None; writer=None; handles=[]; times=[]
    try:
        if a.file:
            if not Path(a.file).is_file(): raise FileNotFoundError(a.file)
            if Path(a.file).suffix.lower() in {'.jpg','.jpeg','.png','.webp','.bmp','.tiff'}:
                image=cv2.imread(a.file)
                if image is None: raise ValueError('Cannot decode image')
            else: cap=cv2.VideoCapture(a.file)
        else: cap=cv2.VideoCapture(a.camera,cv2.CAP_AVFOUNDATION) if platform.system()=='Darwin' else cv2.VideoCapture(a.camera)
        if cap is not None and not cap.isOpened(): raise RuntimeError('Cannot open video source')
        if a.output_image and image is None: raise ValueError('--output-image requires a static image')
        if a.output_video and image is not None: raise ValueError('--output-video requires video or webcam')
        def csv_writer(path,fields):
            if path is None: return None
            path.parent.mkdir(parents=True,exist_ok=True); f=path.open('w',newline=''); handles.append(f); w=csv.writer(f); w.writerow(fields); return w
        kcsv=csv_writer(a.csv,['frame','person_index','person_conf','keypoint_id','keypoint_name','x','y','keypoint_conf','visible'])
        mcsv=csv_writer(a.metrics_csv,['frame','device','size','person_conf_threshold','keypoint_conf_threshold','persons','visible_keypoints','latency_ms'])
        def predict(frame): return model.predict(frame,device=device,imgsz=a.size,conf=a.conf,iou=a.iou,verbose=False)[0]
        index=0
        while True:
            if image is not None:
                if index>=a.repeat: break
                frame=image
            else:
                ok,frame=cap.read()
                if not ok: break
            if a.max_frames and index>=a.max_frames: break
            if index==0:
                for _ in range(a.warmup): predict(frame)
            sync(device); start=time.perf_counter(); result=predict(frame)
            boxes=torch.cat((result.boxes.xyxy,result.boxes.conf[:,None]),dim=1).cpu().numpy()
            points=result.keypoints.data.cpu().numpy()
            sync(device); ms=(time.perf_counter()-start)*1000; times.append(ms)
            visible=0
            for j,person in enumerate(points):
                for k,(x,y,c) in enumerate(person):
                    shown=int(c>=a.kpt_conf and (x!=0 or y!=0)); visible+=shown
                    if kcsv: kcsv.writerow([index,j,float(boxes[j,4]),k,KEYPOINT_NAMES[k],float(x),float(y),float(c),shown])
            if mcsv: mcsv.writerow([index,device,a.size,a.conf,a.kpt_conf,len(boxes),visible,ms])
            out=render(frame,boxes,points,a)
            cv2.putText(out,f'{len(boxes)} persons | {visible} keypoints | {ms:.1f} ms',(8,18),cv2.FONT_HERSHEY_SIMPLEX,.5,(0,255,255),1,cv2.LINE_AA)
            if a.output_image:
                a.output_image.parent.mkdir(parents=True,exist_ok=True)
                if not cv2.imwrite(str(a.output_image),out): raise RuntimeError('Image export failed')
            if a.output_video:
                if writer is None:
                    a.output_video.parent.mkdir(parents=True,exist_ok=True); fps=cap.get(cv2.CAP_PROP_FPS)
                    writer=cv2.VideoWriter(str(a.output_video),cv2.VideoWriter_fourcc(*'mp4v'),fps if fps>0 else 30,(out.shape[1],out.shape[0]))
                    if not writer.isOpened(): raise RuntimeError('Video export failed')
                writer.write(out)
            index+=1
            if not a.no_display:
                cv2.imshow('YOLOv8 Pose',out)
                if cv2.waitKey(0 if image is not None else 1)&255 in (27,ord('q')): break
        if not times: raise RuntimeError('No frames processed')
        mean=sum(times)/len(times)
        print(f'Requested device: {device}')
        print(f'Predictor device: {model.predictor.device}')
        print(f'Backend device: {model.predictor.model.device}')
        print(f'Original model device: {next(model.model.parameters()).device}')
        print(f'Samples: {len(times)} | Mean inference pipeline latency: {mean:.2f} ms | Sequential throughput: {1000/mean:.2f} images/s')
    finally:
        if cap is not None: cap.release()
        if writer is not None: writer.release()
        for f in handles: f.close()
        if not a.no_display: cv2.destroyAllWindows()

if __name__=='__main__': main()
