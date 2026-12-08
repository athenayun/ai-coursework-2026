# Experiment D — Inference Resolution

## Objective

Investigate the relationship between model inference resolution, person detection coverage, anatomical landmark retention, prediction confidence, and computational performance.

## Experimental Configuration

- Model: YOLOv8n-pose
- Input: assets/baseline.jpg
- Inference backend: Apple MPS
- Person confidence threshold: 0.25
- Keypoint confidence threshold: 0.50
- Display width: 1200
- Inference resolutions: 320, 480, 640, 960, 1280

Only the requested inference resolution was intentionally varied.

## Results

| Inference size | Persons | Retained keypoints | Completeness | Latency (ms) | Throughput (img/s) |
|---:|---:|---:|---:|---:|---:|
| 320 | 4 | 54 | 79.41% | 6.96 | 143.72 |
| 480 | 6 | 78 | 76.47% | 10.15 | 98.49 |
| 640 | 8 | 104 | 76.47% | 17.62 | 56.74 |
| 960 | 10 | 122 | 71.76% | 19.90 | 50.26 |
| 1280 | 11 | 142 | 75.94% | 25.15 | 39.76 |

All configurations reported MPS as the predictor and inference backend device.

## Detection Coverage

Increasing inference resolution increased the number of retained person predictions from four to eleven.

Higher-resolution configurations detected additional smaller, overlapping, and partially occluded pedestrians.

Compared with resolution 320, resolution 1280 produced:

- 175% more person predictions.
- Approximately 163% more retained keypoints.
- Approximately 3.61 times the measured inference latency.
- Approximately 72.3% lower sequential throughput.

These results describe the selected input image and do not establish ground-truth detection recall.

## Skeletal Completeness

Skeletal completeness is calculated as:

    retained_keypoints / (detected_persons * 17)

Although the absolute number of retained keypoints increased with resolution, normalized skeletal completeness did not increase consistently.

Resolution 320 achieved the highest aggregate completeness despite producing the fewest person predictions.

This may be explained by selection bias: lower-resolution configurations primarily detected prominent individuals, while higher-resolution configurations included additional challenging subjects.

Completeness should therefore be evaluated alongside detection coverage and matched-person analysis.

## Anatomical Region Retention

| Region | 320 | 480 | 640 | 960 | 1280 |
|---|---:|---:|---:|---:|---:|
| Face | 55.0% | 40.0% | 42.5% | 42.0% | 54.5% |
| Shoulders | 100% | 100% | 100% | 95.0% | 95.5% |
| Elbows | 87.5% | 83.3% | 87.5% | 65.0% | 81.8% |
| Wrists | 87.5% | 75.0% | 68.8% | 60.0% | 63.6% |
| Hips | 100% | 100% | 100% | 95.0% | 95.5% |
| Knees | 87.5% | 100% | 93.8% | 95.0% | 86.4% |
| Ankles | 75.0% | 91.7% | 93.8% | 95.0% | 86.4% |

Shoulders and hips demonstrated relatively stable retention across the tested resolutions.

Facial landmarks and wrists remained challenging. Increasing spatial resolution did not consistently improve retention across all anatomical regions.

## Mean Person Confidence

| Resolution | Mean confidence |
|---:|---:|
| 320 | 0.6672 |
| 480 | 0.6818 |
| 640 | 0.6963 |
| 960 | 0.7317 |
| 1280 | 0.7443 |

Mean person confidence increased across the tested resolutions.

However, the detected population changed between configurations. Matched-person analysis is required to evaluate confidence changes for individual subjects.

## Computational Scaling

| Resolution | Relative nominal pixels | Relative measured latency |
|---:|---:|---:|
| 320 | 0.25 | 0.39 |
| 480 | 0.5625 | 0.58 |
| 640 | 1.00 | 1.00 |
| 960 | 2.25 | 1.13 |
| 1280 | 4.00 | 1.43 |

Nominal square input pixel count scales quadratically with inference resolution.

Observed latency did not scale proportionally with nominal pixel count.

Potential contributing factors include:

- Hardware parallelism and utilization.
- Fixed inference pipeline overhead.
- Memory bandwidth and allocation behavior.
- Aspect-ratio preservation and letterboxing.
- Actual preprocessed tensor dimensions.
- Runtime measurement variability.

Repeated benchmark measurements are required to establish reliable scaling behavior.

## Engineering Considerations

Inference resolution and display resolution serve different purposes.

The inference resolution controls the requested model input size, while display width controls output visualization.

Increasing inference resolution may improve detection coverage and preserve additional spatial information, but introduces additional computational cost.

The optimal resolution depends on application requirements, hardware constraints, acceptable latency, and the importance of detecting smaller or partially occluded subjects.

## Conclusion

Higher inference resolutions increased person prediction coverage, absolute retained keypoint count, mean person confidence, and measured inference latency in the selected scene.

Normalized skeletal completeness did not improve consistently because the detected population changed.

Resolution 640 will remain the controlled baseline for subsequent experiments. Resolution 960 is a candidate for further investigation as a higher-coverage configuration.

## Limitations

- Single input image.
- Single latency measurement per configuration.
- No annotated ground truth.
- No quantitative localization accuracy evaluation.
- No matched-person comparison across resolutions.
- No direct GPU utilization or memory consumption measurements.
- Nominal square pixel counts may differ from actual model input tensor dimensions.
- Confidence-based retention does not establish prediction correctness.