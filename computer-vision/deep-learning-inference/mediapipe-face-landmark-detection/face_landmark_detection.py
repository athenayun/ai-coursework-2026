"""MediaPipe face landmark visualization for video and webcam input."""
import argparse
import platform
import time
from pathlib import Path

import cv2
import mediapipe as mp


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('-f', '--file', type=Path)
    parser.add_argument('-n', '--num_faces', '--num-faces', type=int, default=1)
    parser.add_argument('-w', '--width', type=int)
    parser.add_argument('--refine', action='store_true', help='Show iris connections; the Tasks model always predicts 478 landmarks.')
    parser.add_argument('--model', type=Path, default=Path(__file__).with_name('face_landmarker.task'))
    parser.add_argument('--camera', type=int, default=0)
    parser.add_argument('--output-video', type=Path)
    parser.add_argument('--no-display', action='store_true')
    args = parser.parse_args()
    if args.num_faces < 1 or (args.width is not None and args.width < 2):
        parser.error('Use a positive face count and width of at least 2.')
    if not args.model.is_file():
        parser.error(f'Model not found: {args.model}')
    if args.file and not args.file.is_file():
        parser.error(f'Video not found: {args.file}')
    if args.file and args.output_video and args.file.resolve() == args.output_video.resolve():
        parser.error('Input and output must be different files.')
    vision = mp.tasks.vision
    options = vision.FaceLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(args.model)),
        running_mode=vision.RunningMode.VIDEO,
        num_faces=args.num_faces,
    )
    connections = vision.FaceLandmarksConnections
    source = str(args.file) if args.file else args.camera
    cap = (cv2.VideoCapture(source, cv2.CAP_AVFOUNDATION)
           if not args.file and platform.system() == 'Darwin' else cv2.VideoCapture(source))
    writer = None
    count = 0
    previous_ms = -1
    started = time.monotonic()
    try:
        if not cap.isOpened():
            raise RuntimeError('Cannot open input video or camera.')
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not 0 < fps < 240:
            fps = 30.0
        with vision.FaceLandmarker.create_from_options(options) as detector:
            while True:
                ok, frame = cap.read()
                if not ok:
                    break
                if not args.file:
                    frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                elapsed = int(count * 1000 / fps) if args.file else int((time.monotonic() - started) * 1000)
                timestamp = max(previous_ms + 1, elapsed)
                previous_ms = timestamp
                result = detector.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), timestamp)
                h, w = frame.shape[:2]
                for face in result.face_landmarks:
                    points = [(round(lm.x * w), round(lm.y * h)) for lm in face]
                    groups = [(connections.FACE_LANDMARKS_TESSELATION, (150, 150, 150)),
                              (connections.FACE_LANDMARKS_CONTOURS, (80, 255, 80))]
                    if args.refine:
                        groups.extend([(connections.FACE_LANDMARKS_LEFT_IRIS, (0, 255, 255)),
                                       (connections.FACE_LANDMARKS_RIGHT_IRIS, (0, 255, 255))])
                    for edges, color in groups:
                        for edge in edges:
                            a, b = edge.start, edge.end
                            if max(a, b) < len(points):
                                cv2.line(frame, points[a], points[b], color, 1, cv2.LINE_AA)
                if args.width:
                    frame = cv2.resize(frame, (args.width, max(2, round(h * args.width / w))))
                if args.output_video:
                    if writer is None:
                        args.output_video.parent.mkdir(parents=True, exist_ok=True)
                        h, w = frame.shape[:2]
                        writer = cv2.VideoWriter(str(args.output_video), cv2.VideoWriter_fourcc(*'mp4v'), fps, (w, h))
                        if not writer.isOpened():
                            raise RuntimeError('Cannot initialize video writer.')
                    writer.write(frame)
                count += 1
                if not args.no_display:
                    cv2.imshow('MediaPipe Face Landmarks', frame)
                    if cv2.waitKey(1) & 0xFF in (ord('q'), 27):
                        break
    finally:
        cap.release()
        if writer is not None:
            writer.release()
        if not args.no_display:
            cv2.destroyAllWindows()
    if not count:
        raise RuntimeError('No frames processed.')
    print(f'Processed {count} frames.')
    if args.output_video:
        print(f'Video saved: {args.output_video}')


if __name__ == '__main__':
    main()
