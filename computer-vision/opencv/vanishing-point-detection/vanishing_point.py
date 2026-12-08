"""Classical perspective estimation from Hough line intersections."""
import argparse
from pathlib import Path
import cv2
import numpy as np


def process(frame, args, previous=None):
    h0,w0=frame.shape[:2]
    w=args.width; h=round(h0*w/w0)
    img=cv2.resize(frame,(w,h),interpolation=cv2.INTER_AREA)
    gray=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
    edges=cv2.Canny(cv2.GaussianBlur(gray,(5,5),1.5),50,150)
    closed=cv2.morphologyEx(edges,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    selected=closed.copy()
    if args.roi:
        x0,y0,x1,y1=args.roi
        mask=np.zeros_like(closed); mask[round(y0*h):round(y1*h),round(x0*w):round(x1*w)]=255
        selected=cv2.bitwise_and(closed,mask)
    found=cv2.HoughLinesP(selected,1,np.pi/180,args.hough,minLineLength=args.min_length,maxLineGap=20)
    lines=np.empty((0,4)) if found is None else found.reshape(-1,4).astype(float)
    if len(lines):
        delta=lines[:,2:]-lines[:,:2]
        angle=np.degrees(np.arctan2(delta[:,1],delta[:,0]))
        angle=(angle+90)%180-90
        if args.angle:
            keep=(abs(angle)>=args.angle[0])&(abs(angle)<=args.angle[1]); lines=lines[keep]; angle=angle[keep]
        order=np.argsort(-np.linalg.norm(lines[:,2:]-lines[:,:2],axis=1))[:args.max_lines]
        lines=lines[order]; angle=angle[order]
    pts=np.empty((0,2))
    if len(lines)>=2:
        i,j=np.triu_indices(len(lines),1)
        p=lines[i,:2]; q=lines[j,:2]; r=lines[i,2:]-p; s=lines[j,2:]-q
        cross=lambda a,b:a[:,0]*b[:,1]-a[:,1]*b[:,0]
        d=cross(r,s); good=abs(d)>1e-9
        if args.opposite: good &= angle[i]*angle[j]<0
        p,q,r,s,d=p[good],q[good],r[good],s[good],d[good]
        pts=p+r*(cross(q-p,s)/d)[:,None]
        pts=pts[(pts[:,0]>=-2*w)&(pts[:,0]<=3*w)&(pts[:,1]>=-2*h)&(pts[:,1]<=3*h)]
    raw=None; vp=None
    if len(pts)>=args.min_intersections:
        raw=(np.median if args.aggregate=='median' else np.mean)(pts,axis=0)
        vp=raw if previous is None else args.alpha*raw+(1-args.alpha)*previous
    line_view=img.copy(); overlay=img.copy(); cloud=img.copy()
    for l in lines.astype(int):
        cv2.line(line_view,tuple(l[:2]),tuple(l[2:]),(0,220,0),2)
    for x,y in pts:
        if 0<=x<w and 0<=y<h: cv2.circle(cloud,(round(x),round(y)),2,(0,220,255),-1)
    overlay=line_view.copy()
    if vp is not None and 0<=vp[0]<w and 0<=vp[1]<h:
        cv2.circle(overlay,tuple(np.rint(vp).astype(int)),7,(0,0,255),-1)
    status='No estimate' if vp is None else f'VP ({vp[0]:.1f}, {vp[1]:.1f})'+(' off-screen' if not (0<=vp[0]<w and 0<=vp[1]<h) else '')
    def label(im,title):
        if im.ndim==2: im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
        im=cv2.copyMakeBorder(im,28,0,0,0,cv2.BORDER_CONSTANT,value=(25,25,25))
        cv2.putText(im,title,(8,20),cv2.FONT_HERSHEY_SIMPLEX,.52,(255,255,255),1,cv2.LINE_AA); return im
    if args.detailed:
        result=np.vstack([np.hstack([label(img,'Input'),label(edges,'Canny edges')]),np.hstack([label(selected,'Closed edges / ROI'),label(line_view,f'Accepted lines: {len(lines)}')]),np.hstack([label(cloud,f'Intersections: {len(pts)} (visible subset)'),label(overlay,status)])])
    else:
        result=label(overlay,status)
    return result,vp,len(lines),len(pts)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('-f','--filename',required=True); p.add_argument('-o','--output'); p.add_argument('--width',type=int,default=800)
    p.add_argument('--roi',type=float,nargs=4,metavar=('X0','Y0','X1','Y1')); p.add_argument('--angle',type=float,nargs=2)
    p.add_argument('--opposite',action='store_true'); p.add_argument('--aggregate',choices=['median','mean'],default='median')
    p.add_argument('--alpha',type=float,default=.25); p.add_argument('--hough',type=int,default=60); p.add_argument('--min-length',type=int,default=50)
    p.add_argument('--max-lines',type=int,default=150); p.add_argument('--min-intersections',type=int,default=1)
    p.add_argument('--detailed',action='store_true'); p.add_argument('--no-display',action='store_true'); p.add_argument('--max-frames',type=int,default=0)
    a=p.parse_args()
    if not 0<a.alpha<=1 or a.width<64 or a.max_lines<2 or a.min_intersections<1 or a.hough<1 or a.min_length<1 or a.max_frames<0: p.error('Invalid numeric parameter')
    if a.roi and not (0<=a.roi[0]<a.roi[2]<=1 and 0<=a.roi[1]<a.roi[3]<=1): p.error('ROI must be ordered normalized coordinates')
    if a.angle and not 0<=a.angle[0]<=a.angle[1]<=90: p.error('Angles must be ordered within 0–90 degrees')
    if a.output: Path(a.output).parent.mkdir(parents=True,exist_ok=True)
    if Path(a.filename).suffix.lower() in {'.jpg','.jpeg','.png','.webp','.bmp'}:
        frame=cv2.imread(a.filename)
        if frame is None: p.error('Cannot read image')
        result,vp,n,k=process(frame,a); print(f'Lines={n}, intersections={k}, VP={vp}')
        if a.output and not cv2.imwrite(a.output,result): raise RuntimeError('Image export failed')
        if not a.no_display: cv2.imshow('Vanishing point',result); cv2.waitKey(0); cv2.destroyAllWindows()
        return
    cap=cv2.VideoCapture(a.filename); writer=None; previous=None; count=valid=0
    if not cap.isOpened(): p.error('Cannot open video')
    fps=cap.get(cv2.CAP_PROP_FPS) or 30
    try:
        while not a.max_frames or count<a.max_frames:
            ok,frame=cap.read()
            if not ok: break
            result,previous,n,k=process(frame,a,previous); count+=1; valid+=previous is not None
            if a.output:
                if writer is None:
                    hh,ww=result.shape[:2]; writer=cv2.VideoWriter(a.output,cv2.VideoWriter_fourcc(*'mp4v'),fps,(ww,hh))
                    if not writer.isOpened(): raise RuntimeError('Video export failed')
                writer.write(result)
            if not a.no_display:
                cv2.imshow('Vanishing point',result)
                if cv2.waitKey(max(1,round(1000/fps)))&255 in (27,ord('q')): break
    finally:
        cap.release()
        if writer is not None: writer.release()
        if not a.no_display: cv2.destroyAllWindows()
    print(f'Frames={count}, estimates={valid}')

if __name__=='__main__': main()
