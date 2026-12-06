# A/B Testing: Advertising Campaign Performance

This analysis compares two advertising campaigns run during August 2019. Both datasets record daily spending, impressions, website clicks and purchases, as well as activity between clicking an advert and making a purchase. The aim is to compare how much the campaigns spent, the activity they generated and the cost of acquiring purchases.

## Data

The original [control campaign](AB%20Testing/control_group.csv) and [test campaign](AB%20Testing/test_group.csv) files each contain 30 daily records. Spending is recorded in US dollars. The remaining measures are counts.

The control campaign has no recorded activity figures for 5 August, although its spend is present. I excluded that date from both campaigns for the complete-day comparison rather than estimating the missing purchases and clicks. This gives both campaigns the same 29 days of observed data.

## Comparing the campaigns

Total purchases are useful, but a campaign that spends more may naturally generate more purchases. I therefore compare purchases alongside spending and calculate:

- Clicks per impression: total website clicks divided by total impressions.
- Purchases per click: total purchases divided by total website clicks.
- Cost per click: total spending divided by total website clicks.
- Cost per purchase: total spending divided by total purchases.

The ratios use campaign totals, rather than averaging daily ratios with different denominators. The analysis also compares purchases on each matched date to show how often the test campaign produced more purchases.

## Running the analysis

Run these commands from the repository root with Python 3.11:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python campaign_analysis.py
```

The script writes the campaign totals, ratios, daily purchase comparisons and excluded dates to `results/summary.json`. The original notebook is also available in the [AB Testing folder](AB%20Testing/).

## Limitations

These are daily campaign totals, not individual experimental assignments. The dataset does not establish whether customers were randomly assigned, whether the two campaigns reached the same people, or how purchases were attributed. The comparison is therefore descriptive and cannot establish a causal treatment effect. A purchase-to-click ratio is not necessarily a unique-customer conversion rate. Revenue is not recorded, so return on advertising spend cannot be calculated.
