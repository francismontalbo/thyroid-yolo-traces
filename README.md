# Low Fine-Scale Confidence Does Not Mean YOLO Missed a Thyroid Nodule on Ultrasound

**Accepted at [IEEE ISCAIE 2027](https://www.ihsanyassin.com/cms/conference.php?conf_short_name=iscaie2027)** · [Trace counts](data/traces.csv) · [Rescoring results](data/rescoring.csv) · [Cite](#cite-the-paper)

In thyroid nodule detection on ultrasound, a low score at YOLO’s finest scale can be misleading. Before adjusting it, check whether a coarser scale already found the nodule.

We compared six backbones in **YOLO11s and YOLO26s** across three seeds. With the native and Swin Transformer backbones, we traced **494 nodules in 487 [TN5000](https://doi.org/10.6084/m9.figshare.28455641.v1) validation images** from the first candidate boxes to the final ultrasound detections.

## From a weak score to a final match

We counted a nodule as *weak* when a fine box met the overlap requirement, but no such box scored at least 0.05 for the annotated class. At an intersection over union (IoU) of **0.50**, all 12 traced checkpoints still matched most of these nodules. At **0.75**, only one did.

![Final match rates among weak fine-scale cases: 51.7–79.1% at IoU 0.50 and 30.0–53.6% at IoU 0.75.](assets/matches.svg)

For native YOLO11s at IoU 0.75 (seed 42), **55 of 160** weak cases already had a qualifying coarser box. Of those 55, **48** reached a final match and seven did not. All 55 already had support, so fine-only rescoring could supply a *first* qualifying box for at most **160 − 55 = 105** nodules before selection.

## What to test in computer-aided detection (CAD)

| What the trace shows | What to test next |
| --- | --- |
| No box fits the nodule | Improve box regression. Scores cannot move a box. |
| A box fits but no scale scores it highly enough | Compare fine-only and all-scale rescoring on fixed boxes. |
| A box qualifies but the nodule goes unmatched | Examine selection and one-to-one matching. |

We tested **all-scale rescoring on fixed boxes**. Against each control (unchanged checkpoints and six learned biases), average precision rose in all 12 comparisons, yet average recall at 100 detections fell in 11. The fine-only count is an upper bound, not an observed gain.

## Reproduce the results

```bash
python reproduce.py
python reproduce.py --plot
```

Python 3.9+ · no dependencies or GPU. Check the [aggregate results](data/README.md) and optionally rebuild the chart. No ultrasound images, weights or training pipeline are included.

We reused validation images, could not verify patient independence and had no nodule-free images. These findings do not establish clinical screening performance.

## Cite the paper

Princess Marie Berberabe Melo, Francis Jesmar P. Montalbo, Kimberly I. Marasigan, Lovely Rose Tipan Hernandez, and Alexander A. Hernandez. *Low Fine-Scale Confidence Does Not Mean YOLO Missed a Thyroid Nodule on Ultrasound.* ISCAIE 2027. Accepted.

[BibTeX](CITATION.bib) · [Citation File Format](CITATION.cff) · [Share graphic (PNG)](assets/social-preview.png)
