"""Steady-state YOLOv8 pose inference pipeline benchmark."""
import argparse
import csv
import json
import os
import platform
import time
from pathlib import Path

import cv2
import numpy as np
import torch
import ultralytics
from ultralytics import YOLO


def sync(device):
    if device == 'mps':
        torch.mps.synchronize()


def write_csv(path, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('-f', '--file', default='assets/baseline.jpg')
    p.add_argument('--weights', default='yolov8n-pose.pt')
    p.add_argument('--devices', nargs='+', choices=['cpu', 'mps'], default=['cpu', 'mps'])
    p.add_argument('--sizes', nargs='+', type=int, default=[320, 640, 960, 1280])
    p.add_argument('--warmup', type=int, default=20)
    p.add_argument('--iterations', type=int, default=100)
    p.add_argument('--conf', type=float, default=.25)
    p.add_argument('--kpt-conf', type=float, default=.50)
    p.add_argument('--iou', type=float, default=.70)
    p.add_argument('--output-dir', type=Path, default=Path('results/benchmark'))
    a = p.parse_args()
    if a.iterations < 1 or a.warmup < 1 or any(s < 32 or s % 32 for s in a.sizes):
        p.error('Positive iteration counts and sizes divisible by 32 required.')
    if not all(0 <= v <= 1 for v in (a.conf, a.kpt_conf, a.iou)):
        p.error('Thresholds must be between 0 and 1.')
    if 'mps' in a.devices and not torch.backends.mps.is_available():
        p.error('MPS is unavailable; no silent CPU substitution.')
    frame = cv2.imread(a.file)
    if frame is None:
        p.error(f'Cannot read image: {a.file}')
    a.output_dir.mkdir(parents=True, exist_ok=True)
    metadata = dict(platform=platform.platform(), machine=platform.machine(), python=platform.python_version(), torch=torch.__version__, ultralytics=ultralytics.__version__, opencv=cv2.__version__, cpu_threads=torch.get_num_threads(), mps_fallback=os.environ.get('PYTORCH_ENABLE_MPS_FALLBACK', 'unset'), input_shape=list(frame.shape), arguments=vars(a))
    (a.output_dir/'environment.json').write_text(json.dumps(metadata, indent=2, default=str))
    raw, summary = [], []
    for size in a.sizes:
        for device in a.devices:
            model = YOLO(a.weights)
            def predict():
                return model.predict(frame, device=device, imgsz=size, conf=a.conf, iou=a.iou, batch=1, verbose=False)[0]
            for _ in range(a.warmup):
                predict()
            sync(device)
            actual = str(model.predictor.model.device)
            if actual.split(':')[0] != device:
                raise RuntimeError(f'Requested {device}, backend reports {actual}')
            times, persons, keypoints = [], [], []
            for i in range(a.iterations):
                sync(device)
                start = time.perf_counter()
                result = predict()
                boxes = result.boxes.data.cpu().numpy()
                points = result.keypoints.data.cpu().numpy()
                sync(device)
                ms = (time.perf_counter()-start)*1000
                count = int(np.count_nonzero((points[..., 2] >= a.kpt_conf) & np.any(points[..., :2] != 0, axis=-1)))
                times.append(ms); persons.append(len(boxes)); keypoints.append(count)
                raw.append(dict(device=device, backend=actual, size=size, iteration=i+1, latency_ms=ms, persons=len(boxes), retained_keypoints=count))
            mean = float(np.mean(times))
            row = dict(device=device, backend=actual, size=size, samples=len(times), mean_ms=mean, p50_ms=float(np.median(times)), p95_ms=float(np.percentile(times,95)), std_ms=float(np.std(times)), throughput_img_s=1000/mean, mean_persons=float(np.mean(persons)), mean_keypoints=float(np.mean(keypoints)), min_persons=min(persons), max_persons=max(persons), min_keypoints=min(keypoints), max_keypoints=max(keypoints))
            summary.append(row)
            print(f'{device:3} | size={size:4} | mean={mean:.2f} ms | P95={row["p95_ms"]:.2f} ms | {row["throughput_img_s"]:.2f} img/s | persons={row["mean_persons"]:.1f} | keypoints={row["mean_keypoints"]:.1f}', flush=True)
            write_csv(a.output_dir/'iterations.csv', raw)
            write_csv(a.output_dir/'summary.csv', summary)
            del model
    comparison = []
    for size in a.sizes:
        rows = {r['device']:r for r in summary if r['size']==size}
        if 'cpu' in rows and 'mps' in rows:
            cpu, mps = rows['cpu']['mean_ms'], rows['mps']['mean_ms']
            comparison.append(dict(size=size,cpu_mean_ms=cpu,mps_mean_ms=mps,mps_speedup=cpu/mps,latency_reduction_pct=100*(cpu-mps)/cpu))
    if comparison:
        write_csv(a.output_dir/'comparison.csv', comparison)
    print(f'Results saved to {a.output_dir}')


if __name__ == '__main__':
    main()
