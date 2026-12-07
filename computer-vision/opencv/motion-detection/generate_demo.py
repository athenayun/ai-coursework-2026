"""Generate an original, deterministic motion-detection test video."""
from pathlib import Path
import cv2
import numpy as np

path = Path(__file__).resolve().parent / 'assets' / 'synthetic_motion.mp4'
path.parent.mkdir(exist_ok=True)
w, h, fps = 640, 360, 20
writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*'mp4v'), fps, (w,h))
if not writer.isOpened():
    raise RuntimeError('Cannot create MP4')
try:
    for i in range(480):
        frame = np.full((h,w,3), 225, np.uint8)
        cv2.rectangle(frame,(0,290),(639,359),(190,190,190),-1)
        for x in range(0,w,80):
            cv2.line(frame,(x,290),(x,359),(170,170,170),1)
        if 100 <= i < 180:
            x=30+(i-100)*5
            cv2.rectangle(frame,(x,120),(x+65,185),(30,70,190),-1)
        elif 180 <= i < 260:
            x=30+(i-180)*5
            cv2.rectangle(frame,(x,100),(x+65,165),(30,70,190),-1)
            cv2.circle(frame,(590-(i-180)*5,245),35,(170,70,30),-1)
        elif 260 <= i < 320:
            cv2.circle(frame,(30+(i-260)*8,210),8,(20,20,20),-1)
        elif i >= 320:
            cv2.rectangle(frame,(300,120),(365,185),(30,70,190),-1)
        writer.write(frame)
finally:
    writer.release()
print(path)
