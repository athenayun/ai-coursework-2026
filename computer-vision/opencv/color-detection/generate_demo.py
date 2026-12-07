"""Generate original, deterministic HSV test fixtures."""
from pathlib import Path
import cv2
import numpy as np
P=Path(__file__).resolve().parent/'assets'; P.mkdir(exist_ok=True)
def bgr(h,s=255,v=230): return tuple(int(x) for x in cv2.cvtColor(np.uint8([[[h,s,v]]]),cv2.COLOR_HSV2BGR)[0,0])
def base(): return np.full((270,480,3),190,np.uint8)
def text(im,t,x,y): cv2.putText(im,t,(x,y),cv2.FONT_HERSHEY_SIMPLEX,.45,(35,35,35),1,cv2.LINE_AA)
im=base()
for i,(h,n) in enumerate([(2,'Red H2'),(175,'Red H175'),(60,'Green'),(115,'Blue'),(25,'Yellow'),(145,'Purple')]):
 x=80+(i%3)*160;y=65+(i//3)*130;cv2.circle(im,(x,y),34,bgr(h),-1);text(im,n,x-42,y+55)
cv2.imwrite(str(P/'color_shapes.png'),im)
im=base()
for j in range(2):
 for i,v in enumerate([20,40,80,140,200,255]):
  x=12+i*78;y=45+j*120;cv2.rectangle(im,(x,y),(x+64,y+60),bgr(2,v,230) if j==0 else bgr(2,255,v),-1);text(im,str(v),x+10,y+80)
text(im,'Saturation',12,25);text(im,'Value',12,145);cv2.imwrite(str(P/'color_variations.png'),im)
w=cv2.VideoWriter(str(P/'synthetic_colors.mp4'),cv2.VideoWriter_fourcc(*'mp4v'),15,(480,270))
assert w.isOpened()
for i in range(180):
 im=base()
 if i<90:
  text(im,'Moving color targets',15,25)
  for j,h in enumerate([2,60,115]): cv2.circle(im,(45+(i*3+j*70)%390,65+j*75),24,bgr(h),-1)
 else:
  text(im,'Simulated machine status lights',15,25)
  for j in range(3):
   x=25+j*155;cv2.rectangle(im,(x,65),(x+120,240),(145,145,145),-1);text(im,f'Machine {j+1}',x+10,225)
   for k,h in enumerate([2,60]): cv2.circle(im,(x+60,100+k*65),22,bgr(h) if (i//30+j)%2==k else (65,65,65),-1)
 w.write(im)
w.release()
