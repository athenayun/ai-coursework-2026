"""Extract reproducible candidate frames from the local pose video."""
import argparse
from pathlib import Path
import cv2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--video', type=Path, default=Path('assets/pose_video.mp4'))
    parser.add_argument('--output-dir', type=Path, default=Path('assets/candidates'))
    args = parser.parse_args()
    cap = cv2.VideoCapture(str(args.video))
    try:
        if not cap.isOpened():
            raise RuntimeError(f'Cannot open {args.video}')
        count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if count <= 0:
            raise RuntimeError('Frame count is unavailable')
        args.output_dir.mkdir(parents=True, exist_ok=True)
        for fraction in (0.1, 0.3, 0.5, 0.7, 0.9):
            index = round((count - 1) * fraction)
            cap.set(cv2.CAP_PROP_POS_FRAMES, index)
            ok, frame = cap.read()
            if not ok:
                raise RuntimeError(f'Cannot read frame {index}')
            path = args.output_dir / f'frame_{index:04d}.jpg'
            if not cv2.imwrite(str(path), frame):
                raise RuntimeError(f'Cannot write {path}')
            print(f'Saved {path}')
    finally:
        cap.release()


if __name__ == '__main__':
    main()
