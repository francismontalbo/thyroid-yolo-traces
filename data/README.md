# Reading the aggregate results

The counts and metrics come from the experiments reported in the ISCAIE 2027 paper. We grouped exact duplicate images before splitting [TN5000 v1](https://doi.org/10.6084/m9.figshare.28455641.v1) into 3,412 training, 487 validation and 975 test images. Only **validation** aggregates appear here. The 494 annotations include the original 32-nodule pilot.

## [traces.csv](traces.csv) · Figure 1 and Table V

One row per detector, backbone, seed and minimum intersection over union (IoU). We used strides 8 (fine) and 16 or 32 (coarser), with an exploratory annotated-class score cutoff of 0.05.

| Field | Number of distinct nodules within that row |
| --- | --- |
| `weak` | A fine box meets the IoU threshold, but no such fine box reaches the score cutoff. |
| `covered` | Among weak cases, a coarser box meets both thresholds before selection. |
| `matched` | Among weak cases, the final output gives a correct-class one-to-one match at those thresholds. |

The chart reports `100 × matched / weak`. The bound `weak − covered` counts cases that could gain first support if only fine scores changed. The gap `covered − matched` counts covered cases without a final match. It does not identify which operation caused the loss.

Do not add counts across rows: a nodule may appear in several rows. The distinct-nodule unions and intersections across seeds in Table V cannot be recovered from these totals alone.

## [rescoring.csv](rescoring.csv) · Section III-D and Figure 5

One row per checkpoint and scoring method. Match rows by `system` and `seed`. Both metrics are fractions, averaged over the two classes and ten IoU thresholds from 0.50 to 0.95 in increments of 0.05.

- `ap`: COCO bounding-box average precision.
- `ar100`: COCO average recall with at most 100 detections per image.
- `unchanged`: original checkpoint.
- `bias_only`: six learned biases, one per class and scale.
- `readout`: learned all-scale rescoring with the biases and 768 classifier weights. Candidate coordinates were fixed.

These files support the paired comparisons, not retraining or a fresh calculation of COCO metrics. The repository does not distribute scans, individual predictions or weights. For the original ultrasound data, see [Zhang et al., Scientific Data (2025)](https://doi.org/10.1038/s41597-025-05757-4).
