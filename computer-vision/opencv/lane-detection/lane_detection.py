import argparse
from pathlib import Path
import cv2
import numpy as np


def main():
    p = argparse.ArgumentParser(description='Classical road lane estimation')
    p.add_argument('-f','--file', required=True)
    p.add_argument('--method', choices=['color','canny'], default='color')
    p.add_argument('--roi-top', type=float, default=.55)
    p.add_argument('--roi-bottom', type=float, default=.84)
    p.add_argument('--canny', nargs=2, type=int, default=[50,150])
    p.add_argument('--hough', type=int, default=30)
    p.add_argument('--min-length', type=int, default=25)
    p.add_argument('--max-gap', type=int, default=100)
    p.add_argument('--alpha', type=float, default=.25, help='Weight of current estimate; 1 disables smoothing')
    p.add_argument('--detailed', action='store_true')
    p.add_argument('--no-display', action='store_true')
    p.add_argument('--output-video')
    p.add_argument('--output-image')
    p.add_argument('--capture', type=int, default=0)
    p.add_argument('--limit', type=int, default=0)
    a=p.parse_args()
    if not 0<a.roi_top<a.roi_bottom<=1 or not 0<a.alpha<=1 or not 0<=a.canny[0]<a.canny[1] or min(a.hough,a.min_length)<1 or a.max_gap<0 or min(a.capture,a.limit)<0: p.error('Invalid thresholds or frame parameters')
    cap=cv2.VideoCapture(a.file)
    if not cap.isOpened(): raise SystemExit('Cannot open input video')
    fps=cap.get(cv2.CAP_PROP_FPS) or 30
    prev=[None,None]; writer=None; n=0; both=0; saved=False
    try:
        while True:
            ok, frame=cap.read()
            if not ok: break
            f=cv2.resize(frame,(960,540)); h,w=f.shape[:2]; yt=int(h*a.roi_top); yb=min(h-1,int(h*a.roi_bottom))
            hls=cv2.cvtColor(f,cv2.COLOR_BGR2HLS); hsv=cv2.cvtColor(f,cv2.COLOR_BGR2HSV)
            white=cv2.inRange(hls,(0,180,0),(179,255,255)); yellow=cv2.inRange(hsv,(15,70,70),(40,255,255))
            color=cv2.morphologyEx(white|yellow,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
            edges=cv2.Canny(cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(5,5),0),*a.canny)
            mask=color if a.method=='color' else edges
            roi=np.zeros_like(mask); cv2.fillPoly(roi,[np.array([(int(.05*w),yb),(int(.95*w),yb),(int(.65*w),yt),(int(.35*w),yt)])],255)
            selected=mask&roi
            lines=cv2.HoughLinesP(selected,1,np.pi/180,a.hough,minLineLength=a.min_length,maxLineGap=a.max_gap)
            groups=[[],[]]; segments=f.copy()
            for x1,y1,x2,y2 in ([] if lines is None else lines.reshape(-1,4)):
                dx=int(x2)-int(x1); dy=int(y2)-int(y1)
                if dx==0 or abs(dy/dx)<.35: continue
                side=int(dy/dx>0)
                xb=x1+(yb-y1)*dx/dy
                if (side==0 and not 0<=xb<w*.55) or (side==1 and not w*.45<xb<w): continue
                groups[side].extend([(x1,y1),(x2,y2)])
                cv2.line(segments,(x1,y1),(x2,y2),(0,180,255),2)
            lanes=[]
            for i,pts in enumerate(groups):
                estimate=None
                if len(pts)>=6:
                    vx,vy,x,y=cv2.fitLine(np.array(pts,np.float32),cv2.DIST_L2,0,.01,.01).ravel()
                    if abs(vy)>1e-6:
                        v=np.array([x+(yb-y)*vx/vy,x+(yt-y)*vx/vy])
                        if np.all(np.isfinite(v)) and np.all((v>=0)&(v<w)): estimate=v
                if estimate is not None and prev[i] is not None: estimate=a.alpha*estimate+(1-a.alpha)*prev[i]
                prev[i]=estimate; lanes.append(None if estimate is None else np.rint(estimate).astype(int))
            out=f.copy(); left,right=lanes
            valid=left is not None and right is not None and left[0]<right[0] and left[1]<right[1]
            if valid:
                both+=1; overlay=out.copy(); cv2.fillPoly(overlay,[np.array([(left[0],yb),(left[1],yt),(right[1],yt),(right[0],yb)])],(0,180,0)); out=cv2.addWeighted(out,.78,overlay,.22,0)
            for lane in lanes:
                if lane is not None: cv2.line(out,(lane[0],yb),(lane[1],yt),(0,255,0),5,cv2.LINE_AA)
            cv2.putText(out,f'{a.method} | frame {n} | '+('paired estimate' if valid else 'no valid pair'),(15,30),cv2.FONT_HERSHEY_SIMPLEX,.65,(255,255,255),2,cv2.LINE_AA)
            def panel(im,label):
                if im.ndim==2: im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
                im=cv2.resize(im,(480,270)); im=cv2.copyMakeBorder(im,28,0,0,0,cv2.BORDER_CONSTANT,value=(25,25,25)); cv2.putText(im,label,(8,20),cv2.FONT_HERSHEY_SIMPLEX,.55,(255,255,255),1,cv2.LINE_AA); return im
            detail=np.vstack([np.hstack([panel(f,'Input'),panel(color,'White / yellow mask')]),np.hstack([panel(edges,'Canny edges'),panel(selected,'Selected ROI')]),np.hstack([panel(segments,'Accepted Hough segments'),panel(out,'Lane estimate')])]) if a.detailed or (a.output_image and n==a.capture) else None
            view=detail if a.detailed else out
            if a.output_image and n==a.capture:
                Path(a.output_image).parent.mkdir(parents=True,exist_ok=True)
                if not cv2.imwrite(a.output_image,view): raise RuntimeError('Image export failed')
                saved=True
            if a.output_video:
                if writer is None:
                    Path(a.output_video).parent.mkdir(parents=True,exist_ok=True); writer=cv2.VideoWriter(a.output_video,cv2.VideoWriter_fourcc(*'mp4v'),fps,(view.shape[1],view.shape[0]));
                    if not writer.isOpened(): raise RuntimeError('Video writer failed')
                writer.write(view)
            n+=1
            if not a.no_display:
                cv2.imshow('Lane detection',view)
                if cv2.waitKey(max(1,round(1000/fps)))&255 in (27,ord('q')): break
            if a.limit and n>=a.limit: break
    finally:
        cap.release()
        if writer is not None: writer.release()
        if not a.no_display: cv2.destroyAllWindows()
    print(f'Frames: {n}; paired estimates: {both}; not accuracy metrics')
    if not n or (a.output_image and not saved): raise SystemExit('No frames or requested capture unavailable')

if __name__=='__main__': main()
