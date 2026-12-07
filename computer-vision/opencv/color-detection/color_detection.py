"""HSV color segmentation for images, videos and cameras."""
import argparse
from pathlib import Path
import time
import cv2
import numpy as np

PRESETS = {'red': [(0,40,40,15,255,255),(160,40,40,179,255,255)], 'green': [(30,40,40,90,255,255)], 'blue': [(95,40,40,130,255,255)], 'yellow': [(20,40,40,29,255,255)]}

def mask_range(hsv, bounds):
    h,s,v,H,S,V = bounds
    if h <= H:
        return cv2.inRange(hsv,(h,s,v),(H,S,V))
    return cv2.bitwise_or(cv2.inRange(hsv,(h,s,v),(179,S,V)),cv2.inRange(hsv,(0,s,v),(H,S,V)))

def process(frame, ranges, min_area=20, fps=None):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    combined = np.zeros(frame.shape[:2], np.uint8)
    annotated = frame.copy()
    count = 0
    for name, bounds in ranges.items():
        mask = np.zeros_like(combined)
        for b in bounds:
            mask = cv2.bitwise_or(mask, mask_range(hsv,b))
        combined = cv2.bitwise_or(combined,mask)
        contours,_ = cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
        for c in contours:
            if cv2.contourArea(c) < min_area: continue
            x,y,w,h = cv2.boundingRect(c)
            cv2.drawContours(annotated,[c],-1,(0,255,255),2)
            cv2.putText(annotated,name,(x,max(15,y-5)),cv2.FONT_HERSHEY_SIMPLEX,.5,(0,255,255),1,cv2.LINE_AA)
            count += 1
    extracted = cv2.bitwise_and(frame,frame,mask=combined)
    panels=[]
    for label,img in [('Original',frame),('Binary mask',cv2.cvtColor(combined,cv2.COLOR_GRAY2BGR)),('Color extraction',extracted),('Contours: '+str(count),annotated)]:
        panel=cv2.copyMakeBorder(img,30,0,0,0,cv2.BORDER_CONSTANT,value=(28,28,28))
        cv2.putText(panel,label,(8,21),cv2.FONT_HERSHEY_SIMPLEX,.55,(255,255,255),1,cv2.LINE_AA)
        panels.append(panel)
    if fps is not None: cv2.putText(panels[3],f'FPS {fps:.1f}',(max(0,frame.shape[1]-110),21),cv2.FONT_HERSHEY_SIMPLEX,.45,(255,255,255),1)
    return np.vstack((np.hstack(panels[:2]),np.hstack(panels[2:]))),count

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('-i','-f','--input'); p.add_argument('--camera',type=int,default=0)
    p.add_argument('--colors',nargs='+',choices=PRESETS,default=['red','green'])
    p.add_argument('--hsv',nargs=6,type=int,metavar=('HMIN','SMIN','VMIN','HMAX','SMAX','VMAX'))
    p.add_argument('--interactive',action='store_true'); p.add_argument('--no-display',action='store_true')
    p.add_argument('--min-area',type=float,default=20); p.add_argument('--width',type=int,default=480)
    p.add_argument('--output-image'); p.add_argument('--output-video'); p.add_argument('--capture',nargs='*',default=[])
    a=p.parse_args()
    if a.width<100 or a.min_area<0: p.error('Invalid width or area')
    if a.interactive and a.no_display: p.error('Trackbars require display')
    if a.hsv and (any(not 0<=x<=m for x,m in zip(a.hsv,[179,255,255,179,255,255])) or a.hsv[1]>a.hsv[4] or a.hsv[2]>a.hsv[5]): p.error('Invalid HSV bounds')
    if a.no_display and not a.input: p.error('Headless mode requires a file input')
    ranges={'custom':[a.hsv]} if a.hsv else {c:PRESETS[c] for c in a.colors}
    image_mode=bool(a.input and Path(a.input).suffix.lower() in {'.png','.jpg','.jpeg','.bmp','.webp','.tif','.tiff'})
    if image_mode and a.output_video: p.error('Video output requires video or camera')
    cap=None; writer=None
    if image_mode:
        still=cv2.imread(a.input)
        if still is None: p.error('Cannot read image')
        fps=25
    else:
        cap=cv2.VideoCapture(a.input if a.input else a.camera)
        if not cap.isOpened(): p.error('Cannot open input')
        fps=cap.get(cv2.CAP_PROP_FPS) or 25
        if not np.isfinite(fps) or fps<=0: fps=25
    names=['H min','S min','V min','H max','S max','V max']
    if a.interactive:
        cv2.namedWindow('HSV controls')
        for n,x,m in zip(names,a.hsv or [160,40,40,15,255,255],[179,255,255,179,255,255]): cv2.createTrackbar(n,'HSV controls',x,m,lambda _:None)
    captures={int(x.split(':',1)[0]):x.split(':',1)[1] for x in a.capture}
    def save(path,img):
        path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
        if not cv2.imwrite(str(path),img): raise IOError(f'Cannot write {path}')
    index=0; last=time.perf_counter()
    try:
        while True:
            if image_mode: frame=still.copy()
            else:
                ok,frame=cap.read()
                if not ok: break
            frame=cv2.resize(frame,(a.width,max(1,round(frame.shape[0]*a.width/frame.shape[1]))))
            if a.interactive:
                b=[cv2.getTrackbarPos(n,'HSV controls') for n in names]
                ranges={'custom':[b]}
            now=time.perf_counter(); result,count=process(frame,ranges,a.min_area,None if image_mode or a.no_display else 1/max(now-last,1e-6)); last=now
            if a.output_video:
                if writer is None:
                    path=Path(a.output_video); path.parent.mkdir(parents=True,exist_ok=True)
                    writer=cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*'mp4v'),fps,(result.shape[1],result.shape[0]))
                    if not writer.isOpened(): raise IOError('Cannot open video writer')
                writer.write(result)
            if index in captures: save(Path('screenshots')/(captures[index]+'.png'),result); print(index,count)
            if a.output_image and image_mode: save(a.output_image,result)
            if not a.no_display:
                cv2.imshow('HSV detection',result)
                key=cv2.waitKey(30 if image_mode else max(1,round(1000/fps))) & 255
                if key in (27,ord('q')): break
                if key==ord('s'): save(Path('screenshots')/f'capture_{time.time_ns()}.png',result)
            elif image_mode: break
            index+=1
    finally:
        if cap is not None: cap.release()
        if writer is not None: writer.release()
        if not a.no_display: cv2.destroyAllWindows()
if __name__=='__main__': main()
