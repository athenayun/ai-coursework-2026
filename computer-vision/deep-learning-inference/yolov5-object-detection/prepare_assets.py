"""Extract reproducible still images and create a controlled darkened variant."""
from pathlib import Path
import cv2
import numpy as np

assets = Path('assets')
assets.mkdir(exist_ok=True)
for source, target in [('coffee_cup.mov','coffee_cup.jpg'),('cat.mp4','cat.jpg')]:
    cap = cv2.VideoCapture(str(assets/source))
    cap.set(cv2.CAP_PROP_POS_MSEC,1000)
    ok,frame=cap.read()
    if not ok:
        cap.set(cv2.CAP_PROP_POS_FRAMES,0)
        ok,frame=cap.read()
    cap.release()
    if not ok: raise RuntimeError(f'Cannot read {source}')
    cv2.imwrite(str(assets/target),frame)
street=cv2.imread(str(assets/'street.jpg'))
if street is not None:
    cv2.imwrite(str(assets/'low_light.jpg'),np.round(street.astype(np.float32)*.35).astype(np.uint8))
else:
    print('Add street.jpg and rerun to generate low_light.jpg.')
