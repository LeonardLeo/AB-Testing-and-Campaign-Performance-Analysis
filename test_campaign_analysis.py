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


def test_duplicate_date_and_mixed_campaigns(tmp_path):
    from campaign_analysis import FIELDS

    path = tmp_path / "data.csv"
    header = ";".join(FIELDS)
    row = "Control;1.08.2019;20;100;80;10;8;6;4;2"
    path.write_text(header + "\n" + row + "\n" + row + "\n")
    with pytest.raises(ValueError, match="Duplicate"):
        load(path)
    path.write_text(header + "\n" + row + "\n" +
                    row.replace("Control;1.", "Test;2.") + "\n")
    with pytest.raises(ValueError, match="one campaign"):
        load(path)


@pytest.mark.parametrize("value", ["-1", "nan", "inf", "1.5"])
def test_invalid_counts(tmp_path, value):
    from campaign_analysis import FIELDS

    path = tmp_path / "data.csv"
    path.write_text(";".join(FIELDS) + "\n" +
                    f"Control;1.08.2019;20;{value};80;10;8;6;4;2\n")
    with pytest.raises(ValueError, match="Invalid|Non-integer"):
        load(path)
