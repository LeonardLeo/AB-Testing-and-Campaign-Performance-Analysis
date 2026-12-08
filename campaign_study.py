"""Exact descriptive decompositions and missing-day scenarios."""
import hashlib
import json
from pathlib import Path
from campaign_analysis import load, compare, campaign_summary, ratio

ROOT=Path("AB Testing")

def decomposition(a,b):
    """Symmetric two-factor decomposition of purchases = clicks × purchases/click."""
    x,y=a["totals"]["clicks"],b["totals"]["clicks"]
    r,s=a["purchases_per_click"],b["purchases_per_click"]
    if r is None or s is None:
        return None
    volume=(y-x)*(r+s)/2
    rate=(s-r)*(x+y)/2
    gap=b["totals"]["purchases"]-a["totals"]["purchases"]
    if abs(volume+rate-gap)>1e-8:
        raise ValueError("Decomposition does not reconcile")
    return {"click_volume":volume,"purchase_rate":rate,"gap":gap}

def missing_day(control,test,recorded):
    dates=recorded["excluded_incomplete_dates"]
    if len(dates)!=1 or recorded["unmatched_control_dates"] or recorded["unmatched_test_dates"]:
        return None
    day=dates[0]
    a,b=control[day],test[day]
    if a["purchases"] is not None or any(v is None for v in (a["spend"],b["spend"],b["purchases"])):
        return None
    ct=recorded["control"]["totals"];tt=recorded["test"]["totals"]
    cp=ct["purchases"];tp=tt["purchases"]+b["purchases"]
    cs=ct["spend"]+a["spend"];ts=tt["spend"]+b["spend"]
    if not tp or not ts:
        return None
    return {"date":day,"known_control_purchases":cp,"test_purchases":tp,
            "control_spend":cs,"test_spend":ts,"test_day_purchases":b["purchases"],
            "control_day_spend":a["spend"],"purchase_tie":tp-cp,
            "cost_tie":cs*tp/ts-cp,
            "scenario_max":int(max(1000,tp-cp+500))}

def build(control,test,recorded):
    fresh=compare(control,test)
    if any(fresh[k]!=v for k,v in recorded.items() if k!="source_sha256"):
        raise ValueError("Recorded analysis differs from source")
    dates=fresh["matched_complete_dates"]
    daily=[{"date":day,"control":control[day],"test":test[day]} for day in dates]
    omission=[]
    for day in dates:
        subset=[d for d in dates if d!=day]
        if not subset: continue
        a,b=campaign_summary(control,subset),campaign_summary(test,subset)
        omission.append({"date":day,"purchases":b["totals"]["purchases"]-a["totals"]["purchases"],
                         "cost":None if a["cost_per_purchase"] is None or b["cost_per_purchase"] is None else b["cost_per_purchase"]-a["cost_per_purchase"]})
    return {"summary":fresh,"daily":daily,"decomposition":decomposition(fresh["control"],fresh["test"]),
            "omission":omission,"missing":missing_day(control,test,fresh),
            "incomplete":[{"date":day,"control":control[day],"test":test[day]} for day in fresh["excluded_incomplete_dates"]]}

def from_files(control=ROOT/"control_group.csv",test=ROOT/"test_group.csv",metrics=Path("results/summary.json")):
    recorded=json.loads(metrics.read_text())
    for key,path in (("control",control),("test",test)):
        if hashlib.sha256(path.read_bytes()).hexdigest()!=recorded["source_sha256"][key]:
            raise ValueError("Input fingerprint mismatch: "+key)
    return build(load(control),load(test),recorded)
