"""Create a standalone SVG from the campaign analysis results."""
import argparse
import json
from pathlib import Path


def render(result):
    c, t = result["control"], result["test"]
    panels = [
        ("Website clicks", c["totals"]["clicks"], t["totals"]["clicks"], ",.0f", ""),
        ("Purchases", c["totals"]["purchases"], t["totals"]["purchases"], ",.0f", ""),
        ("Cost per purchase", c["cost_per_purchase"], t["cost_per_purchase"], ".2f", "$"),
    ]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="350" viewBox="0 0 900 350" role="img" aria-labelledby="title desc">',
             '<title id="title">Advertising campaign performance</title>',
             '<desc id="desc">Comparison of clicks, purchases and cost per purchase for the control and test campaigns.</desc>',
             '<rect width="900" height="350" rx="14" fill="#f5f7fa"/>',
             '<g font-family="Arial,sans-serif" fill="#17283c">',
             '<text x="28" y="40" font-size="24" font-weight="700">Advertising campaign performance</text>',
             f'<text x="28" y="65" font-size="15" fill="#516173">{len(result["matched_complete_dates"])} matched days | each panel has its own scale</text>']
    for i, (label, left, right, fmt, prefix) in enumerate(panels):
        x = 28 + 286 * i
        parts.append(f'<rect x="{x}" y="89" width="272" height="205" rx="10" fill="#fff" stroke="#d9e0e7"/>')
        parts.append(f'<text x="{x+16}" y="117" font-size="17" font-weight="700">{label}</text>')
        maximum = max((v for v in (left, right) if v is not None), default=0)
        for j, (name, value, colour) in enumerate([("Control", left, "#245b85"), ("Test", right, "#a75820")]):
            y = 150 + j * 65
            width = 240 * value / maximum if maximum and value is not None else 0
            display = prefix + format(value, fmt) if value is not None else "N/A"
            parts.append(f'<text x="{x+16}" y="{y}" font-size="13">{name}</text>')
            parts.append(f'<text x="{x+256}" y="{y}" font-size="15" text-anchor="end" font-weight="700">{display}</text>')
            parts.append(f'<rect x="{x+16}" y="{y+10}" width="{width:.2f}" height="14" rx="4" fill="{colour}"/>')
    parts += ['<text x="28" y="326" font-size="13" fill="#516173">Source: control and test campaign CSVs. Lower cost per purchase is preferable.</text>', '</g>', '</svg>']
    return "\n".join(parts) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("summary", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render(json.loads(args.summary.read_text(encoding="utf-8"))), encoding="utf-8")
