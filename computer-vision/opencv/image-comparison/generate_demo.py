"""Generate original, deterministic PCB-like test fixtures (not real PCBs)."""
from pathlib import Path
import cv2
import numpy as np

def main():
    out=Path(__file__).parent/'assets'; out.mkdir(exist_ok=True)
    rng=np.random.default_rng(42)
    board=np.full((480,720,3),(52,93,37),np.uint8)
    cv2.rectangle(board,(12,12),(707,467),(120,155,100),3)
    for i in range(45):
        x,y=rng.integers([30,35],[680,440]); dx=int(rng.integers(12,65)); dy=int(rng.integers(-30,30))
        cv2.polylines(board,[np.array([[x,y],[x+dx,y],[x+dx,y+dy]])],False,(75,165,180),2)
        cv2.circle(board,(x,y),4,(145,205,220),-1); cv2.circle(board,(x,y),2,(35,55,30),-1)
    for i,(x,y) in enumerate([(90,80),(290,70),(500,85),(110,290),(320,300),(530,290)]):
        cv2.rectangle(board,(x,y),(x+85,y+65),(25,28,28),-1)
        for j in range(6):
            for xx in (x-10,x+85): cv2.rectangle(board,(xx,y+5+j*10),(xx+10,y+9+j*10),(175,185,185),-1)
        cv2.putText(board,f'U{i+1}',(x+14,y+38),0,.65,(180,185,175),1,cv2.LINE_AA)
    cv2.putText(board,'SYNTHETIC PCB / REV A',(210,450),0,.65,(180,220,180),1,cv2.LINE_AA)
    base=board.copy(); cv2.rectangle(board,(240,195),(335,245),(180,190,195),-1); cv2.rectangle(board,(255,195),(320,245),(45,55,65),-1)
    missing=board.copy(); missing[190:250,235:340]=base[190:250,235:340]
    surface=board.copy(); cv2.line(surface,(420,165),(475,235),(190,205,220),8); cv2.rectangle(surface,(565,105),(595,135),(52,93,37),-1)
    combined=surface.copy(); combined[190:250,235:340]=missing[190:250,235:340]
    M=cv2.getRotationMatrix2D((360,240),9,1); M[:,2]+=(12,-8)
    warp=lambda im:cv2.warpAffine(im,M,(720,480),borderValue=(20,20,20))
    for name,img in dict(reference=board,identical=board,missing_component=missing,surface_defects=surface,misaligned=warp(board),illumination=cv2.convertScaleAbs(board,alpha=.75,beta=15),combined=warp(combined)).items(): cv2.imwrite(str(out/f'pcb_{name}.png'),img)
if __name__=='__main__': main()
