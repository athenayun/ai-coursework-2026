# Experiment C — Keypoint Confidence Threshold

## Objective

Investigate the effect of individual keypoint confidence filtering on skeletal completeness, anatomical landmark retention, and downstream pose-based applications.

## Experimental Configuration

- Model: YOLOv8n-pose
- Input: assets/baseline.jpg
- Inference backend: Apple MPS
- Inference resolution: 640
- Person confidence threshold: 0.25
- Keypoint confidence thresholds: 0.15, 0.25, 0.50, 0.70, 0.90

Only the keypoint confidence threshold was intentionally varied.

## Results

| Keypoint confidence | Persons | Retained keypoints | Completeness | Latency (ms) |
|---:|---:|---:|---:|---:|
| 0.15 | 8 | 131 | 96.32% | 11.35 |
| 0.25 | 8 | 125 | 91.91% | 15.67 |
| 0.50 | 8 | 104 | 76.47% | 18.74 |
| 0.70 | 8 | 83 | 61.03% | 13.23 |
| 0.90 | 8 | 62 | 45.59% | 16.70 |

The number of detected persons remained unchanged across all configurations.

Each exported keypoint CSV contained 136 rows, corresponding to eight persons with 17 keypoints each. The original keypoint confidence scores were identical across the five experiments.

The threshold affected the retention status of individual landmarks rather than the underlying model predictions.

## Person Confidence vs. Keypoint Confidence

Person confidence filtering determines whether an entire person prediction is retained.

Keypoint confidence filtering determines whether individual anatomical landmarks within a retained person prediction are accepted.

A person may therefore have a valid bounding box while containing an incomplete or entirely filtered skeleton.

## Anatomical Landmark Analysis

| Anatomical region | Maximum keypoints | Retained at 0.50 | Retained at 0.90 |
|---|---:|---:|---:|
| Face | 40 | 17 | 1 |
| Shoulders | 16 | 16 | 12 |
| Elbows | 16 | 14 | 5 |
| Wrists | 16 | 11 | 4 |
| Hips | 16 | 16 | 14 |
| Knees | 16 | 15 | 14 |
| Ankles | 16 | 15 | 12 |

Facial landmarks and wrists were more sensitive to increasing confidence thresholds than hips, knees, and shoulders in the selected image.

Potential contributing factors include viewpoint, occlusion, spatial resolution, and anatomical context. These factors were not independently isolated in this experiment.

## Individual Prediction Analysis

| Person index | Person confidence | Kpt 0.15 | Kpt 0.25 | Kpt 0.50 | Kpt 0.70 | Kpt 0.90 |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 0.8823 | 15 | 15 | 12 | 11 | 11 |
| 1 | 0.8699 | 16 | 15 | 13 | 11 | 9 |
| 2 | 0.8590 | 17 | 17 | 16 | 16 | 10 |
| 3 | 0.7760 | 17 | 14 | 10 | 1 | 0 |
| 4 | 0.7474 | 17 | 16 | 11 | 8 | 6 |
| 5 | 0.5720 | 17 | 17 | 16 | 15 | 10 |
| 6 | 0.5091 | 15 | 14 | 11 | 11 | 8 |
| 7 | 0.3543 | 17 | 17 | 15 | 10 | 8 |

Person 3 retained no keypoints at a threshold of 0.90 despite having a person detection confidence of approximately 0.7760.

Person 7 retained eight keypoints at the same threshold despite having a considerably lower person detection confidence of approximately 0.3543.

These results reinforce that person confidence and keypoint completeness describe different properties of a pose prediction.

## Evaluation Metrics

Skeletal completeness:

    retained_keypoints / (detected_persons * 17)

Anatomical region retention:

    retained_region_keypoints / maximum_region_keypoints

Task-specific keypoint completeness:

    retained_required_keypoints / total_required_keypoints

These metrics describe confidence-based landmark availability rather than ground-truth pose accuracy.

The exported CSV field named `visible` represents threshold-based retention in this application. It should not be interpreted as annotated physical visibility.

## Downstream Engineering Considerations

Pose-based applications should validate the availability and confidence of required anatomical landmarks before calculating joint angles, body orientation, movement patterns, or other geometric features.

For example, elbow angle calculation requires shoulder, elbow, and wrist landmarks. Missing any of these landmarks can invalidate the calculation even when overall skeletal completeness is high.

Potential strategies include:

- Task-specific landmark validation.
- Confidence-aware geometric calculations.
- Temporal smoothing across consecutive frames.
- Explicit handling of incomplete or uncertain poses.
- Application-specific confidence thresholds.

## Performance Considerations

Changing the keypoint confidence threshold affects prediction filtering and visualization rather than reducing the neural network's initial keypoint prediction computation.

No consistent latency trend was observed across the tested thresholds.

Single-sample measurements are insufficient to establish statistically reliable performance differences.

## Conclusion

Increasing the keypoint confidence threshold reduced skeletal completeness without changing the number of detected persons.

The baseline threshold of 0.50 will be retained for subsequent experiments to maintain experimental consistency.

This threshold is not established as universally optimal.

## Limitations

- Single input image.
- No annotated ground truth.
- No quantitative landmark localization accuracy evaluation.
- Confidence scores are not necessarily calibrated probabilities of correctness.
- Anatomical region differences may be scene-dependent.
- Single measured latency sample per configuration.