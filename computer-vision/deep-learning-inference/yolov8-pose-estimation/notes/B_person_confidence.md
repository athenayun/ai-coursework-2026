# Experiment B — Person Confidence Threshold

## Objective

Investigate the relationship between person detection confidence, person retention, skeletal completeness, and inference pipeline performance in YOLOv8 pose estimation.

## Experimental Configuration

- Model: YOLOv8n-pose
- Input: assets/baseline.jpg
- Inference backend: Apple MPS
- Inference resolution: 640
- Keypoint confidence threshold: 0.50
- Person confidence thresholds: 0.15, 0.25, 0.50, 0.70, 0.90

Only the person confidence threshold was intentionally varied.

## Results

| Person confidence | Persons | Retained keypoints | Skeletal completeness | Latency (ms) |
|---|---:|---:|---:|---:|
| 0.15 | 8 | 104 | 76.47% | 12.93 |
| 0.25 | 8 | 104 | 76.47% | 20.72 |
| 0.50 | 7 | 89 | 74.79% | 21.14 |
| 0.70 | 5 | 62 | 72.94% | 18.47 |
| 0.90 | 0 | 0 | N/A | 12.10 |

## Technical Concepts

Person detection confidence represents the model's confidence in a person-level prediction, whereas keypoint confidence represents confidence associated with individual anatomical landmarks.

These scores describe different prediction properties and should not be treated as interchangeable or calibrated probabilities of correctness.

Person-level filtering removes an entire prediction, including all associated keypoints. Keypoint-level filtering determines which individual landmarks are retained within an accepted person prediction.

## Individual Prediction Analysis

| Person index | Person confidence | Retained keypoints |
|---:|---:|---:|
| 0 | 0.882275 | 12/17 |
| 1 | 0.869913 | 13/17 |
| 2 | 0.858994 | 16/17 |
| 3 | 0.775980 | 10/17 |
| 4 | 0.747405 | 11/17 |
| 5 | 0.572027 | 16/17 |
| 6 | 0.509144 | 11/17 |
| 7 | 0.354331 | 15/17 |

Person 7 had a detection confidence of approximately 0.3543 but retained 15 of 17 keypoints. Increasing the person confidence threshold to 0.50 removed this entire pose prediction.

Person 5 similarly retained 16 keypoints despite having a moderate person detection confidence of approximately 0.5720.

These observations demonstrate that higher person detection confidence does not necessarily imply greater skeletal completeness.

## Evaluation Metrics

Skeletal completeness:

    retained_keypoints / (detected_persons * 17)

Baseline keypoint preservation:

    retained_keypoints / baseline_retained_keypoints

Skeletal completeness is undefined when no persons are detected.

At a person confidence threshold of 0.70, only 59.62% of the baseline keypoints were preserved.

Keypoint retention measures confidence-based filtering, not ground-truth localization accuracy.

## Performance Considerations

Increasing the person confidence threshold primarily affects prediction filtering and postprocessing rather than substantially reducing neural network forward-pass computation.

The measured latency did not exhibit a consistent relationship with the confidence threshold.

Each configuration contained only one measured sample. Consequently, the measurements are insufficient to establish statistically reliable performance differences.

## Engineering Implications

Aggressive person-level confidence filtering may remove useful skeletal information from downstream applications such as human activity recognition, fall detection, and crowd analysis.

Threshold selection should consider application-specific requirements, including missed detections, false positives, skeletal completeness, and landmark reliability.

## Conclusion

For the selected test image, a person confidence threshold of 0.25 provided the same person and keypoint retention as 0.15.

Increasing the threshold reduced both person retention and skeletal completeness among retained predictions.

The baseline threshold of 0.25 will be maintained for subsequent experiments. This is an image-specific experimental decision rather than a universally optimal threshold.

## Limitations

- Single input image.
- No annotated ground truth.
- No quantitative precision, recall, or pose accuracy evaluation.
- Single measured latency sample per configuration.
- Keypoint completeness does not establish anatomical correctness.
- MPS backend verification does not exclude individual CPU fallback operations.