"""Compare the two advertising campaigns using matched, observed days."""
import argparse
import csv
import json
import hashlib
import math
import statistics
from datetime import datetime
from pathlib import Path

FIELDS = ("Campaign Name", "Date", "Spend [USD]", "# of Impressions", "Reach",
          "# of Website Clicks", "# of Searches", "# of View Content",
          "# of Add to Cart", "# of Purchase")
METRICS = ("spend", "impressions", "reach", "clicks", "searches",
           "views", "cart", "purchases")


def load(path):
    data = {}
    names = set()
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter=";")
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("Unexpected campaign columns")
        for row in reader:
            if None in row or any(v is None for v in row.values()):
                raise ValueError("Malformed campaign row")
            name = row["Campaign Name"].strip()
            if not name:
                raise ValueError("Missing campaign name")
            names.add(name)
            day = datetime.strptime(row["Date"], "%d.%m.%Y").date().isoformat()
            if day in data:
                raise ValueError("Duplicate campaign date")
            values = {}
            for name, field in zip(METRICS, FIELDS[2:]):
                raw = row[field].strip()
                value = float(raw) if raw else None
                if value is not None and (not math.isfinite(value) or value < 0):
                    raise ValueError(f"Invalid {name} on {day}")
                if value is not None and name != "spend" and not value.is_integer():
                    raise ValueError(f"Non-integer count on {day}")
                values[name] = value
            data[day] = values
    if len(names) != 1:
        raise ValueError("Expected exactly one campaign in each file")
    return data


def ratio(n, d):
    return n / d if d else None


def campaign_summary(data, dates):
    totals = {key: sum(data[day][key] for day in dates) for key in METRICS}
    return {
        "totals": totals,
        "clicks_per_impression": ratio(totals["clicks"], totals["impressions"]),
        "purchases_per_click": ratio(totals["purchases"], totals["clicks"]),
        "cost_per_click": ratio(totals["spend"], totals["clicks"]),
        "cost_per_purchase": ratio(totals["spend"], totals["purchases"]),
    }


def compare(control, test):
    shared = sorted(control.keys() & test.keys())
    dates = [d for d in shared if all(control[d][k] is not None and
             test[d][k] is not None for k in METRICS)]
    if not dates:
        raise ValueError("No complete paired campaign dates")
    left, right = campaign_summary(control, dates), campaign_summary(test, dates)
    differences = [test[d]["purchases"] - control[d]["purchases"] for d in dates]
    sensitivity = {}
    if len(dates) > 1:
        # Drop each date once to assess sensitivity to an influential day.
        purchase_gaps, cost_gaps = [], []
        for omitted in dates:
            subset = [d for d in dates if d != omitted]
            a, b = campaign_summary(control, subset), campaign_summary(test, subset)
            purchase_gaps.append(b["totals"]["purchases"] - a["totals"]["purchases"])
            if a["cost_per_purchase"] is not None and b["cost_per_purchase"] is not None:
                cost_gaps.append(b["cost_per_purchase"] - a["cost_per_purchase"])
        sensitivity = {
            "purchase_gap_range": [min(purchase_gaps), max(purchase_gaps)],
            "cost_per_purchase_gap_range": [min(cost_gaps), max(cost_gaps)] if cost_gaps else None,
        }
    return {
        "leave_one_day_out": sensitivity,
        "daily_purchases": [
            {"date": d, "control": control[d]["purchases"], "test": test[d]["purchases"]}
            for d in dates
        ],
        "control_dates": len(control), "test_dates": len(test),
        "matched_complete_dates": dates,
        "excluded_incomplete_dates": sorted(set(shared) - set(dates)),
        "unmatched_control_dates": sorted(control.keys() - test.keys()),
        "unmatched_test_dates": sorted(test.keys() - control.keys()),
        "control": left, "test": right,
        "mean_daily_purchase_difference": statistics.mean(differences),
        "median_daily_purchase_difference": statistics.median(differences),
        "test_days_with_more_purchases": sum(d > 0 for d in differences),
        "test_days_with_fewer_purchases": sum(d < 0 for d in differences),
        "purchase_tie_days": sum(d == 0 for d in differences),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--control", type=Path, default=Path("AB Testing/control_group.csv"))
    parser.add_argument("--test", type=Path, default=Path("AB Testing/test_group.csv"))
    parser.add_argument("--output", type=Path, default=Path("results/summary.json"))
    args = parser.parse_args()
    result = compare(load(args.control), load(args.test))
    result["source_sha256"] = {
        "control": hashlib.sha256(args.control.read_bytes()).hexdigest(),
        "test": hashlib.sha256(args.test.read_bytes()).hexdigest(),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
