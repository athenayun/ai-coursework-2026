"""Reference-based visual inspection with optional feature alignment."""
import argparse
from pathlib import Path
import cv2
import numpy as np
from skimage.metrics import structural_similarity


def align(ref, test):
    sift = cv2.SIFT_create()
    k1, d1 = sift.detectAndCompute(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), None)
    k2, d2 = sift.detectAndCompute(cv2.cvtColor(test, cv2.COLOR_BGR2GRAY), None)
    if d1 is None or d2 is None or len(d2) < 2:
        raise ValueError('Insufficient feature descriptors; try --no-align only for registered images.')
    pairs = cv2.FlannBasedMatcher(dict(algorithm=1, trees=5), dict(checks=50)).knnMatch(d1, d2, k=2)
    good = [p[0] for p in pairs if len(p)==2 and p[0].distance < .7*p[1].distance]
    if len(good)<10:
        raise ValueError(f'Insufficient matches: {len(good)}/10')
    a = np.float32([k1[m.queryIdx].pt for m in good])
    b = np.float32([k2[m.trainIdx].pt for m in good])
    H, inliers = cv2.findHomography(b, a, cv2.RANSAC, 5.0)
    if H is None or inliers is None or not np.isfinite(H).all() or inliers.sum()<10 or inliers.mean()<.3:
        raise ValueError('Homography estimation failed or has insufficient inliers.')
    h,w = ref.shape[:2]
    aligned = cv2.warpPerspective(test,H,(w,h))
    valid = cv2.warpPerspective(np.full(test.shape[:2],255,np.uint8),H,(w,h))
    valid = cv2.erode(np.uint8(valid==255)*255,np.ones((9,9),np.uint8))
    if np.mean(valid>0)<.3:
        raise ValueError('Insufficient valid overlap.')
    selected = [m for m, keep in zip(good, inliers.ravel()) if keep]
    selected = selected[::max(1, (len(selected)+29)//30)]
    matches = cv2.drawMatches(ref,k1,test,k2,selected,None,matchColor=(0,255,0),flags=2)
    return aligned,valid,matches,f'{int(inliers.sum())}/{len(good)} inliers'


def compare(ref,test,args):
    if args.no_align:
        if ref.shape!=test.shape: raise ValueError('--no-align requires equal image dimensions.')
        aligned=test.copy(); valid=np.full(ref.shape[:2],255,np.uint8); matches=None; info='Alignment disabled'
    else:
        aligned,valid,matches,info=align(ref,test)
    a,b=[cv2.GaussianBlur(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY),(3,3),0) for x in (ref,aligned)]
    if args.method=='ssim':
        _, sim=structural_similarity(a,b,data_range=255,full=True)
        score=float(sim[valid>0].mean())
        heat=np.uint8(np.clip((1-sim)*127.5,0,255))
        raw=np.uint8(sim<args.ssim_threshold)*255
        metric=f'Valid-region mean SSIM: {score:.4f}'
    else:
        heat=cv2.absdiff(a,b); raw=np.uint8(heat>args.abs_threshold)*255
        metric=f'Valid-region mean absolute difference: {heat[valid>0].mean():.2f}'
    heat[valid==0]=0; raw=cv2.bitwise_and(raw,valid)
    kernel=np.ones((3,3),np.uint8)
    mask=cv2.morphologyEx(cv2.dilate(raw,kernel,iterations=2),cv2.MORPH_CLOSE,kernel)
    mask=cv2.bitwise_and(mask,valid); mask[[0,-1],:]=0; mask[:,[0,-1]]=0
    n,labels,stats,_=cv2.connectedComponentsWithStats(mask)
    result=aligned.copy(); count=0; boxes=[]
    for x,y,w,h,area in stats[1:]:
        if args.min_area<=area<.5*ref.shape[0]*ref.shape[1] and area/(w*h)>=args.min_extent:
            count+=1; boxes.append((x,y,w,h)); cv2.rectangle(result,(x,y),(x+w-1,y+h-1),(0,0,255),4)
            cv2.putText(result,str(count),(x,max(20,y-5)),0,.7,(0,0,255),2,cv2.LINE_AA)
    print(f'{info}; {metric}; candidate regions: {count}')
    def panel(img,title):
        if img.ndim==2: img=cv2.cvtColor(img,cv2.COLOR_GRAY2BGR)
        img=cv2.resize(img,(480,320)); out=cv2.copyMakeBorder(img,30,0,0,0,cv2.BORDER_CONSTANT,value=(30,30,30))
        cv2.putText(out,title,(8,21),cv2.FONT_HERSHEY_SIMPLEX,.55,(255,255,255),1,cv2.LINE_AA); return out
    panels=[panel(ref,'Reference'),panel(test,'Inspection input'),panel(aligned,'Aligned inspection'),panel(valid,'Valid overlap'),panel(heat,args.method.upper()+' difference map'),panel(mask,'Difference mask'),panel(result,f'Candidate regions: {count}'),panel(matches if matches is not None else np.zeros_like(ref),info)]
    if args.detailed:
        return np.vstack([np.hstack(panels[i:i+2]) for i in range(0,8,2)])
    colored=cv2.applyColorMap(heat,cv2.COLORMAP_INFERNO)
    colored[valid==0]=(80,80,80)
    primary=np.vstack([np.hstack([panel(ref,'Reference'),panel(aligned,'Inspection in reference coordinates')]),np.hstack([panel(colored,args.method.upper()+' difference (dark to bright)'),panel(result,f'Candidate regions: {count}')])])
    header=np.full((65,960,3),30,np.uint8)
    cv2.putText(header,metric,(10,24),0,.65,(255,255,255),1,cv2.LINE_AA)
    cv2.putText(header,info+f' | Regions: {count}',(10,50),0,.6,(255,255,255),1,cv2.LINE_AA)
    rows=[header,primary]
    for i,(x,y,w,h) in enumerate(boxes[:3],1):
        pad=15; x0=max(0,x-pad); y0=max(0,y-pad); x1=min(ref.shape[1],x+w+pad); y1=min(ref.shape[0],y+h+pad)
        def crop_panel(im,title):
            crop=im[y0:y1,x0:x1]; scale=min(480/crop.shape[1],160/crop.shape[0]); resized=cv2.resize(crop,(max(1,int(crop.shape[1]*scale)),max(1,int(crop.shape[0]*scale))))
            canvas=np.full((190,480,3),30,np.uint8); hh,ww=resized.shape[:2]; canvas[30:30+hh,(480-ww)//2:(480-ww)//2+ww]=resized
            cv2.putText(canvas,title,(8,21),0,.55,(255,255,255),1,cv2.LINE_AA); return canvas
        rows.append(np.hstack([crop_panel(ref,f'Region {i}: reference'),crop_panel(aligned,f'Region {i}: inspection')]))
    return np.vstack(rows)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('-f1',required=True); p.add_argument('-f2',required=True)
    p.add_argument('--no-align',action='store_true'); p.add_argument('--method',choices=['ssim','absdiff'],default='ssim')
    p.add_argument('--ssim-threshold',type=float,default=.57); p.add_argument('--abs-threshold',type=int,default=25)
    p.add_argument('--min-area',type=int,default=16); p.add_argument('--min-extent',type=float,default=.1)
    p.add_argument('--detailed',action='store_true'); p.add_argument('--no-display',action='store_true'); p.add_argument('-o','--output','--output-image',dest='output')
    args=p.parse_args()
    if not (-1<=args.ssim_threshold<=1 and 0<=args.abs_threshold<=255 and args.min_area>0 and 0<=args.min_extent<=1): p.error('Invalid threshold or filter.')
    try:
        ref,test=[cv2.imread(x) for x in (args.f1,args.f2)]
        if ref is None or test is None: raise ValueError('Cannot read input image.')
        if min(*ref.shape[:2],*test.shape[:2])<7: raise ValueError('Images must be at least 7 x 7.')
        cv2.setRNGSeed(42)
        result=compare(ref,test,args)
        if args.output:
            Path(args.output).parent.mkdir(parents=True,exist_ok=True)
            if not cv2.imwrite(args.output,result): raise ValueError('Cannot write output image.')
        if not args.no_display and not args.output:
            cv2.namedWindow('Image comparison',cv2.WINDOW_NORMAL); cv2.imshow('Image comparison',result); cv2.resizeWindow('Image comparison',720,900); cv2.waitKey(0); cv2.destroyAllWindows()
    except (ValueError,cv2.error) as e: p.exit(1,f'Error: {e}\n')

if __name__=='__main__': main()
