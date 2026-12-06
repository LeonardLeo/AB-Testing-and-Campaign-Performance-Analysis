import pytest
from campaign_analysis import compare, load, METRICS, ratio
from pathlib import Path


def record(value):
    return dict.fromkeys(METRICS, value)


def test_matching_and_missing_values():
    incomplete = record(10)
    incomplete["purchases"] = None
    result = compare({"a": record(10), "b": incomplete, "c": record(1)},
                     {"a": record(20), "b": record(40), "d": record(2)})
    assert result["matched_complete_dates"] == ["a"]
    assert result["excluded_incomplete_dates"] == ["b"]
    assert result["unmatched_control_dates"] == ["c"]
    assert result["unmatched_test_dates"] == ["d"]
    assert result["mean_daily_purchase_difference"] == 10
    assert result["test"]["cost_per_purchase"] == 1


def test_no_shared_data():
    with pytest.raises(ValueError, match="No complete"):
        compare({"a": record(10)}, {"b": record(10)})


def test_zero_denominator():
    assert ratio(1, 0) is None


def test_original_campaign_files():
    root = Path("AB Testing")
    control = load(root / "control_group.csv")
    test = load(root / "test_group.csv")
    result = compare(control, test)
    assert len(control) == len(test) == 30
    assert len(result["matched_complete_dates"]) == 29
    assert result["excluded_incomplete_dates"] == ["2019-08-05"]
    assert sum(result[k] for k in ("test_days_with_more_purchases",
        "test_days_with_fewer_purchases", "purchase_tie_days")) == 29
