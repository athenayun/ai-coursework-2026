import cv2 as c
import numpy as np
from pathlib import Path

def main():
    rng=np.random.default_rng(42)
    w,h=1500,480
    scene=np.zeros((h,w,3),np.uint8); scene[:]=(220,190,145)
    for x in range(0,w,180):
        peak=int(rng.integers(35,150)); c.fillPoly(scene,[np.array([[x-120,300],[x+60,peak],[x+240,300]])],(125,115,100)); c.fillPoly(scene,[np.array([[x+15,peak+65],[x+60,peak],[x+110,peak+70],[x+60,peak+45]])],(235,235,230))
    scene[300:]=(110,150,80)
    for _ in range(650):
        x=int(rng.integers(w)); y=int(rng.integers(275,h)); s=int(rng.integers(5,24)); col=tuple(map(int,rng.integers([25,55,20],[90,140,75]))); c.fillPoly(scene,[np.array([[x,y-s],[x-s//2,y],[x+s//2,y]])],col)
    for x in range(80,w,190):
        y=335+int(rng.integers(60)); c.rectangle(scene,(x,y),(x+48,y+32),(170,205,230),-1); c.fillPoly(scene,[np.array([[x-5,y],[x+24,y-22],[x+53,y]])],(45,65,130)); c.putText(scene,str(x),(x,y+23),0,.45,(30,30,30),1)
    planar=np.full((h,w,3),235,np.uint8)
    for i in range(180):
        x=int(rng.integers(20,w-50)); y=int(rng.integers(25,h-20)); col=tuple(map(int,rng.integers(30,190,3))); c.circle(planar,(x,y),int(rng.integers(4,15)),col,2); c.putText(planar,str(i),(x+10,y),0,.45,col,1)
    def save(folder,name,img):
        p=Path('assets')/folder; p.mkdir(parents=True,exist_ok=True); c.imwrite(str(p/(name+'.png')),img)
    for i,name in enumerate(['left','center','right']):
        crop=scene[:,i*350:i*350+800]; save('landscape',name,crop); save('exposure',name,c.convertScaleAbs(crop,alpha=[1,.75,1.12][i])); save('different_resolution',name,c.resize(crop,None,fx=[1,.75,1.2][i],fy=[1,.75,1.2][i])); save('planar',name,planar[:,i*350:i*350+800])
    save('insufficient_overlap','left',scene[:,:500]); save('insufficient_overlap','right',np.full((480,500,3),180,np.uint8))
if __name__=='__main__': main()
