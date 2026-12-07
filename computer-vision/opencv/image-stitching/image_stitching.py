import argparse
from pathlib import Path
import cv2 as cv
import numpy as np

STATUS={0:'OK',1:'NEED_MORE_IMGS',2:'HOMOGRAPHY_EST_FAIL',3:'CAMERA_PARAMS_ADJUST_FAIL'}
def main():
    p=argparse.ArgumentParser(description='OpenCV panorama and scan stitching')
    p.add_argument('--images',nargs='+'); p.add_argument('-f1'); p.add_argument('-f2'); p.add_argument('-f3'); p.add_argument('--mode',choices=['panorama','scans'],default='panorama'); p.add_argument('--no-normalize',action='store_true'); p.add_argument('--no-display',action='store_true'); p.add_argument('--output',default='panorama_result.jpg'); p.add_argument('--output-image'); a=p.parse_args()
    paths=a.images or [x for x in [a.f1,a.f2,a.f3] if x]
    if len(paths)<2: p.error('Provide at least two images')
    images=[cv.imread(x) for x in paths]
    if any(x is None for x in images): p.error('Unreadable input image')
    h=images[0].shape[0]; normalized=images if a.no_normalize else [cv.resize(x,(round(x.shape[1]*h/x.shape[0]),h)) for x in images]
    stitcher=cv.Stitcher_create(cv.Stitcher_PANORAMA if a.mode=='panorama' else cv.Stitcher_SCANS)
    status,pano=stitcher.stitch(normalized); label=STATUS.get(status,str(status)); print(f'{a.mode}: {label}')
    def write(path,img):
        Path(path).parent.mkdir(parents=True,exist_ok=True)
        if not cv.imwrite(path,img): raise OSError(path)
    if status==0: write(a.output,pano); print(f'Panorama: {pano.shape[1]} x {pano.shape[0]}')
    width=1100
    def panel(img,w,h):
        scale=min(w/img.shape[1],h/img.shape[0]); r=cv.resize(img,(max(1,round(img.shape[1]*scale)),max(1,round(img.shape[0]*scale)))); out=np.full((h,w,3),28,np.uint8); out[:r.shape[0],:r.shape[1]]=r; return out
    canvas=np.full((680,width,3),28,np.uint8); cv.putText(canvas,f'{a.mode.upper()} | {label} | {len(images)} inputs',(15,30),0,.8,(240,240,240),2)
    cell=width//len(images)
    for i,img in enumerate(images):
        canvas[65:265,i*cell:(i+1)*cell]=panel(img,cell,200); cv.putText(canvas,f'Input {i+1}: {img.shape[1]} x {img.shape[0]}',(i*cell+8,58),0,.45,(220,220,220),1)
    cv.putText(canvas,'Stitched output' if status==0 else 'No panorama produced - check overlap and texture',(15,300),0,.7,(230,230,230),2)
    if status==0: canvas[315:680]=panel(pano,width,365)
    if a.output_image: write(a.output_image,canvas)
    if not a.no_display: cv.imshow('Image stitching',canvas); cv.waitKey(0); cv.destroyAllWindows()
    return 0 if status==0 else 1
if __name__=='__main__': raise SystemExit(main())
