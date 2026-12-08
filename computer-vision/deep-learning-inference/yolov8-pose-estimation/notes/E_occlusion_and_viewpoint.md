# Experiment E — Occlusion and Viewpoint Analysis

## Objective

Investigate the robustness of pretrained YOLOv8 pose estimation under controlled synthetic occlusion and naturally occurring variations in human visibility and viewpoint.

## Experimental Configuration

- Model: YOLOv8n-pose
- Backend: Apple MPS
- Person confidence threshold: 0.25
- Keypoint confidence threshold: 0.50
- Inference resolution: 640
- Display width: 1200
- Original input: assets/baseline.jpg

Four synthetic occlusion variants were generated using solid grey rectangular masks:

- Head occlusion
- Upper-body occlusion
- Lower-body occlusion
- Large occlusion

The inference configuration remained fixed while the input image was modified.

## Scene-Level Results

| Occlusion | Persons | Retained keypoints | Latency (ms) | Throughput (img/s) |
|---|---:|---:|---:|---:|
| Baseline | 8 | 104 | 11.70 | 85.46 |
| Head | 8 | 97 | 13.01 | 76.84 |
| Upper body | 8 | 89 | 20.34 | 49.16 |
| Lower body | 8 | 103 | 14.55 | 68.74 |
| Large | 7 | 83 | 12.88 | 77.63 |

Person detection count remained unchanged under partial occlusion, although retained keypoint counts decreased.

Large occlusion resulted in the loss of the target-person prediction.

## Target-Person Analysis

The target pedestrian was matched across experiments using spatial location rather than prediction index.

| Occlusion | Person index | Confidence | Retained keypoints | Completeness |
|---|---:|---:|---:|---:|
| Baseline | 2 | 85.9% | 16 | 94.1% |
| Head | 2 | 81.5% | 12 | 70.6% |
| Upper body | 6 | 57.2% | 6 | 35.3% |
| Lower body | 3 | 77.4% | 15 | 88.2% |
| Large | N/A | N/A | N/A | N/A |

Prediction indices changed between inference runs and should not be interpreted as persistent person identities.

Target-person analysis revealed substantial pose degradation that was not apparent from aggregate person detection counts.

## Head Occlusion

The model retained the target-person detection despite the absence of direct facial information.

Remaining torso and limb features provided sufficient visual evidence for detection.

## Upper-Body Occlusion

The model retained the target-person prediction using predominantly lower-body information.

Person confidence decreased from 85.9% to 57.2%, while retained keypoints decreased from 16 to 6.

This demonstrates that person detection and skeletal completeness are distinct evaluation dimensions.

## Lower-Body Occlusion

The model retained 15 of 17 keypoints despite the obstruction of the lower legs.

Some predicted landmarks extended into the artificially occluded region.

A retained keypoint does not necessarily correspond to a physically visible anatomical feature.

## Large Occlusion

No corresponding target-person prediction survived the configured inference filtering pipeline.

This does not establish whether lower-confidence internal candidate predictions existed.

## Scene-Level Versus Target-Level Evaluation

| Occlusion | Target keypoints | Other persons' keypoints | Total |
|---|---:|---:|---:|
| Baseline | 16 | 88 | 104 |
| Head | 12 | 85 | 97 |
| Upper body | 6 | 83 | 89 |
| Lower body | 15 | 88 | 103 |
| Large | 0 | 83 | 83 |

Changes were also observed in predictions associated with other pedestrians.

Possible contributing factors include receptive fields, contextual dependencies, postprocessing behavior, and JPEG recompression.

The exact cause was not isolated.

## Natural Occlusion and Viewpoint

The baseline scene contains:

- Front-facing pedestrians.
- Side-facing pedestrians.
- Rear-facing pedestrians.
- Overlapping individuals.
- Partially truncated individuals.

Viewpoint and occlusion influence the availability of anatomical evidence.

Rear-facing and side-facing individuals may have fewer observable facial landmarks despite retaining useful torso and limb predictions.

Missing landmarks do not necessarily indicate incorrect model behavior.

## Engineering Considerations

Physical visibility, predicted landmark location, keypoint confidence, and localization accuracy represent different concepts.

Downstream applications should implement task-specific quality gates rather than relying exclusively on person detection confidence.

For example, knee-angle estimation requires sufficiently reliable hip, knee, and ankle landmarks.

Incomplete or low-confidence predictions should be handled explicitly.

## Limitations

- Single source image and one deliberately occluded target.
- Artificial rectangular masks may not represent realistic occlusion.
- No annotated ground-truth landmark coordinates or visibility labels.
- No quantitative localization accuracy evaluation.
- Spatial matching was used instead of persistent tracking identifiers.
- JPEG recompression introduces a potential confounding variable.
- Viewpoint observations are qualitative.
- Single latency measurement per configuration.
- Retained keypoints represent confidence-based filtering rather than verified physical visibility.

## Conclusion

YOLOv8n-pose retained person detections under partial occlusion, but skeletal completeness and person confidence varied substantially depending on the occluded anatomical region.

Upper-body occlusion caused the largest target-person pose degradation among the partial occlusion conditions.

Large occlusion removed the target-person prediction entirely at the configured threshold.

The results demonstrate the importance of evaluating individual predictions, anatomical landmark availability, and downstream application requirements in addition to aggregate detection counts.