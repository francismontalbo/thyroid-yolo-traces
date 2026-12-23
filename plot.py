"""Small, dependency-free SVG chart. Rebuild with python reproduce.py --plot."""
from html import escape

INK, MUTED = "#142f40", "#425d6c"
TEAL, RUST = "#006766", "#a43e16"


def draw(rates, systems, seeds, dest):
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="552" '
        'viewBox="0 0 1000 552" role="img" aria-labelledby="title desc">',
        '<title id="title">Final matches despite weak fine-scale scores</title>',
        '<desc id="desc">Each line pairs the same checkpoint at two overlap thresholds. '
        'Eligibility changes with the threshold. Counts are in data/traces.csv.</desc>',
        '<rect width="1000" height="552" fill="#f8faf9"/>',
        '<g font-family="Arial, Helvetica, sans-serif">',
    ]
    add = parts.append

    def text(x, y, label, size=18, color=INK, weight=400, anchor="start"):
        add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{color}">{escape(str(label))}</text>')

    def line(x, y, end_x, end_y, color, width=1, dash="none"):
        add(f'<line x1="{x}" y1="{y}" x2="{end_x}" y2="{end_y}" '
            f'stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>')

    def marker(x, y, iou):
        if iou == 0.5:
            add(f'<circle cx="{x}" cy="{y}" r="6.7" fill="{TEAL}"/>')
        else:
            add(f'<path d="M{x} {y-7}l7 7 -7 7 -7 -7Z" stroke="{RUST}" '
                'stroke-width="2.7" fill="#f8faf9"/>')

    def pos(pct):
        if not 20 <= pct <= 90:
            raise ValueError("Expand the plotted axis for these data.")
        return round(230 + 7.6 * (pct - 20), 2)

    text(29, 39, "Final matches despite weak fine-scale scores", 28, INK, 700)
    text(29, 70, "Share of eligible nodules matched in the final output", 19, MUTED)
    text(970, 39, "TN5000", 19, TEAL, 700, "end")
    text(970, 70, "12 checkpoints", 18, MUTED, 400, "end")
    line(30, 90, 970, 90, "#bdcdce")
    text(30, 121, "Detector", 17, MUTED, 700)
    text(178, 121, "Seed", 17, MUTED, 700, "middle")
    for t in range(20, 91, 10):
        mid = t == 50
        text(pos(t), 121, f"{t}%", 17, INK if mid else MUTED, 700 if mid else 400, "middle")
        line(pos(t), 135, pos(t), 490, "#637c86" if mid else "#dae3e5",
             1.6 if mid else 1, "4 4" if mid else "none")
    for iou, x, color in [(0.75, 798, RUST), (0.50, 900, TEAL)]:
        marker(x, 115, iou)
        text(x+13, 121, f"IoU {iou:.2f}", 16, color, 700)

    for i, system in enumerate(systems):
        host, backbone = system.split("-")
        center = 176 + 91 * i
        text(30, center-4, host, 20, INK, 700)
        text(30, center+19, "Native" if backbone == "native" else "Swin-T", 18, MUTED)
        if i:
            line(30, center-46, 970, center-46, "#cedbdc")
        for j, seed in enumerate(seeds):
            y = center + 26 * (j - 1)
            text(178, y+6, seed, 17, MUTED, 400, "middle")
            strict, loose = [rates[system, seed, t] for t in (0.75, 0.50)]
            line(pos(strict), y, pos(loose), y, "#8aa5ab", 2.4)
            marker(pos(strict), y, 0.75)
            marker(pos(loose), y, 0.50)
            text(870, y+6, f"{strict:.1f}%", 18, RUST, 700, "end")
            text(970, y+6, f"{loose:.1f}%", 18, TEAL, 700, "end")
    line(30, 495, 970, 495, "#bdcdce")
    text(30, 529, "Each line pairs one checkpoint. The eligible nodules can differ between IoU thresholds.", 18, MUTED)
    add("</g></svg>")
    dest.parent.mkdir(exist_ok=True)
    dest.write_bytes(("\n".join(parts) + "\n").encode("utf-8"))
