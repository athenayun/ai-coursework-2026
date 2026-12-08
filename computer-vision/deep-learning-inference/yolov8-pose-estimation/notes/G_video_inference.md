# G — Video Inference and Temporal Consistency

## Video Inference and Temporal Consistency

Multi-person pose estimation on pedestrian footage
using YOLOv8n-pose and Apple MPS acceleration.

![Video Pose Estimation](../demos/pose_video_result.gif)

The demonstration illustrates frame-by-frame person
detection, keypoint estimation, and skeleton visualization.

See [Video Inference Notes](../notes/G_video_inference.md)
for the methodology and limitations.

## Objective

Extend YOLOv8 pose estimation from static images to video sequences and investigate pose consistency across consecutive frames.

## Experimental Configuration

| Parameter | Value |
|---|---|
| Model | YOLOv8n-pose |
| Device | Apple MPS |
| Input resolution | 640 |
| Detection confidence | 0.25 |
| Keypoint confidence | 0.50 |
| Output display width | 1200 |

## Methodology

Video frames are processed sequentially using YOLOv8 pose estimation. Detected persons, keypoints and skeleton connections are visualized on each frame.

The annotated frames are exported as an MP4 video and converted into a GIF using FFmpeg for portfolio demonstration.

## Temporal Consistency

Temporal consistency describes how stable model predictions remain across consecutive frames.

Important aspects include:

- **Detection continuity:** Whether a person remains detected across frames.
- **Keypoint stability:** Whether predicted joint locations change smoothly.
- **Skeleton continuity:** Whether skeleton connections remain visible.
- **Occlusion robustness:** Whether predictions remain stable when body parts become temporarily obscured.
- **Prediction flickering:** Whether detections or keypoints repeatedly appear and disappear.

## Results

Video inference and annotated video export were completed successfully.

A GIF demonstration was generated for repository documentation.

## Limitations

- Inference is performed independently on each frame.
- Persistent person tracking and temporal smoothing are not implemented.
- Temporal consistency has not been quantitatively evaluated.
- The demonstration does not establish general pose estimation accuracy.

## Generated Outputs

- `demos/pose_video_result.mp4`
- `demos/pose_video_result.gif`
- `results/video_keypoints.csv`
- `results/video_metrics.csv`

## Conclusion

This experiment demonstrates the application of YOLOv8 pose estimation to video sequences, extending the previous static-image experiments to sequential visual data.