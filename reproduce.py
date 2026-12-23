"""Reproduce Figure 1 percentages, Table V bounds, and paired AP/AR comparisons."""
import argparse
import csv
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
SYSTEMS = ("YOLO11s-native", "YOLO11s-SwinT", "YOLO26s-native", "YOLO26s-SwinT")
SEEDS = (17, 42, 73)
IOUS = (0.50, 0.75)
ARMS = ("unchanged", "bias_only", "readout")


def read_table(file, column, levels, fields, cast):
    """Index by checkpoint and condition; never pair sorted rows by position."""
    result = {}
    with (HERE / "data" / file).open(newline="", encoding="utf-8-sig") as fp:
        for row in csv.DictReader(fp):
            level = row[column] if column == "arm" else float(row[column])
            key = (row["system"], int(row["seed"]), level)
            if key in result:
                raise ValueError(f"Duplicate row in {file}: {key}")
            result[key] = tuple(cast(row[k]) for k in fields)
    expected = set(product(SYSTEMS, SEEDS, levels))
    if result.keys() != expected:
        raise ValueError(f"Missing or unexpected rows in {file}: {expected ^ result.keys()}")
    return result


def summarize():
    traces = read_table("traces.csv", "iou", IOUS, ("weak", "covered", "matched"), int)
    scores = read_table("rescoring.csv", "arm", ARMS, ("ap", "ar100"), float)
    rates = {}
    print("System          Seed   IoU  Weak  Covered  Matched  Bound  Gap   Match %")
    for key in sorted(traces):
        system, seed, iou = key
        weak, covered, matched = traces[key]
        if not 0 <= matched <= covered <= weak <= 494 or weak == 0:
            raise ValueError(f"Inconsistent counts: {key}")
        # Only previously unsupported nodules can gain first candidate support.
        bound = weak - covered
        gap = covered - matched
        rates[key] = 100 * matched / weak
        print(f"{system:<15} {seed:>4}  {iou:.2f}  {weak:4}  {covered:7}  {matched:7}"
              f"  {bound:5}  {gap:3}   {rates[key]:5.1f}")

    for iou in IOUS:
        values = [r for (_, _, t), r in rates.items() if t == iou]
        print(f"IoU {iou:.2f}: {min(values):.1f}% to {max(values):.1f}%; "
              f"{sum(v > 50 for v in values)} of {len(values)} checkpoints above 50%.")

    if not all(0 <= x <= 1 for pair in scores.values() for x in pair):
        raise ValueError("AP and AR@100 must be fractions between 0 and 1.")
    for control in ("unchanged", "bias_only"):
        higher_ap = lower_ar = 0
        for system, seed in product(SYSTEMS, SEEDS):
            ap, ar = scores[system, seed, "readout"]
            base_ap, base_ar = scores[system, seed, control]
            higher_ap += ap > base_ap
            lower_ar += ar < base_ar
        print(f"All-scale rescoring vs {control}: higher AP in {higher_ap} of 12; "
              f"lower AR@100 in {lower_ar} of 12.")
    return rates


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plot", action="store_true", help="Regenerate the README chart.")
    args = parser.parse_args()
    values = summarize()
    if args.plot:
        from plot import draw
        draw(values, SYSTEMS, SEEDS, HERE / "assets" / "matches.svg")
