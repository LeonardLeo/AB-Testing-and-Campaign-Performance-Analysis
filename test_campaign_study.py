import json
import pytest
from pathlib import Path
from campaign_analysis import load,compare
from campaign_study import build,decomposition,from_files
from campaign_report import render

@pytest.fixture(scope="module")
def study():
    a,b=[load(Path("AB Testing")/name) for name in ("control_group.csv","test_group.csv")]
    return build(a,b,compare(a,b))

def test_exact_decomposition(study):
    d=study["decomposition"]
    assert d["click_volume"]>0
    assert d["purchase_rate"]<0
    assert d["gap"]==-292
    assert d["click_volume"]+d["purchase_rate"]==pytest.approx(-292)

def test_omission_reconciles(study):
    q=study["omission"]
    assert len(q)==29
    assert [min(x["purchases"] for x in q),max(x["purchases"] for x in q)]==[-723,263]
    assert min(x["cost"] for x in q)>0

def test_missing_day(study):
    m=study["missing"]
    assert m["date"]=="2019-08-05"
    assert m["purchase_tie"]==476
    assert m["test_day_purchases"]==768
    assert m["known_control_purchases"]+m["purchase_tie"]==m["test_purchases"]
    assert m["cost_tie"]<0

def test_source_consistency():
    a,b=[load(Path("AB Testing")/name) for name in ("control_group.csv","test_group.csv")]
    r=compare(a,b)
    r["control"]["totals"]["purchases"]+=1
    with pytest.raises(ValueError,match="differs"):
        build(a,b,r)

def test_script_escaping():
    assert r"\u003c/script>" in render({"x":"</script>"})


def test_incomplete_values_preserved(study):
    row=study["incomplete"][0]
    assert row["control"]["purchases"] is None
    assert row["control"]["spend"]==1835
    assert row["test"]["purchases"]==768
    assert len(study["daily"])==29
