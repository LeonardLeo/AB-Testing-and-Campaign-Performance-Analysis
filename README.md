# Advertising Campaign Performance Analysis

The test campaign attracted more clicks, but the control campaign recorded more purchases at a lower cost. Using daily advertising records from August 2019, I compared the campaigns to understand where that difference came from and whether the conclusion would change if a single day were removed or an incomplete record were accounted for.

![Campaign performance comparison with recorded event totals and a purchase-gap decomposition](docs/screenshots/desktop-overview.jpg)

[Daily records](docs/screenshots/desktop-days.jpg) | [Sensitivity analysis](docs/screenshots/desktop-sensitivity.jpg)

Mobile: [Performance](docs/screenshots/mobile-overview.jpg) | [Daily records](docs/screenshots/mobile-days.jpg) | [Sensitivity](docs/screenshots/mobile-sensitivity.jpg)

## The campaign records

The [control](AB%20Testing/control_group.csv) and [test](AB%20Testing/test_group.csv) files each contain 30 daily records, covering 1 to 30 August 2019. They record advertising spend, impressions, reach, website clicks, searches, content views, additions to cart and purchases.

On 5 August the control campaign recorded $1,835 in spend but had no activity counts. I exclude that date from both campaigns in the primary comparison, leaving 29 complete paired days. The known values for 5 August remain available in the date inspector and the separate missing-day analysis.

The input loader checks dates, duplicate records, column names, campaign labels and numeric values. File fingerprints link the generated report to the exact source files.

## Comparing the campaigns

| Measure (29 complete days) | Control | Test |
| --- | ---: | ---: |
| Spend | $66,818 | $74,595 |
| Impressions | 3,177,233 | 2,123,249 |
| Website clicks | 154,303 | 175,107 |
| Searches | 64,418 | 70,463 |
| Content views | 56,370 | 54,882 |
| Cart additions | 37,700 | 25,490 |
| Purchases | 15,161 | 14,869 |
| Clicks per impression | 4.86% | 8.25% |
| Purchases per click | 9.83% | 8.49% |
| Cost per click | $0.433 | $0.426 |
| Cost per purchase | $4.41 | $5.02 |

The test campaign had over a million fewer impressions but 20,804 more clicks. It spent $7,777 more, recorded 292 fewer purchases and cost approximately $0.61 more per recorded purchase.

The ratios use totals over the same observed dates. Cost per purchase, for example, is total spend divided by total purchases, rather than the average of daily cost ratios. These are ratios of recorded events; the files do not link impressions, clicks and purchases to individual people.

### Explaining the purchase gap

Purchase totals can be expressed as clicks multiplied by purchases per click. I separate the difference between the campaigns using a symmetric two-factor decomposition.

Let C be the number of clicks and R be purchases per click. Subscripts 0 and 1 refer to the control and test campaigns.

- Click volume contribution: (C1 − C0) × (R0 + R1) / 2
- Purchase-rate contribution: (R1 − R0) × (C0 + C1) / 2

| Component | Purchase difference |
| --- | ---: |
| Higher click volume | +1,905.32 |
| Lower purchases-per-click ratio | −2,197.32 |
| Net difference | −292.00 |

The two terms add exactly to the observed purchase difference before rounding. The lower purchase ratio offsets the advantage in click volume. This is an arithmetic explanation of the totals, not a causal estimate of the campaign's effect on sales.

## How performance varied by day

![Daily purchase differences with date range controls and individual date inspection](docs/screenshots/desktop-days.jpg)

The daily report lets you compare purchases, clicks, spend and cost per purchase over a selected date range. Selecting an individual date displays its recorded values and the paired difference. Incomplete dates remain excluded from the paired totals.

The test campaign recorded more purchases on 16 of the complete dates, fewer on 12 and the same number on one. Its median daily purchase difference was +16, despite the negative total difference.

I repeated the comparison 29 times, omitting one complete date at a time. The total purchase gap ranged from −723 to +263, whereas the test campaign's additional cost per purchase stayed between $0.36 and $0.77. The purchase ranking is sensitive to individual days; the cost ranking is consistent across these checks.

## What if the missing control purchases were known?

![Leave-one-day-out comparison and missing-day purchase scenario](docs/screenshots/desktop-sensitivity.jpg)

The test campaign recorded 768 purchases and spent $2,297 on 5 August. The control campaign's spend is known, but its purchase count is not.

Including the recorded spend from that date gives full-period expenditure of $68,653 for control and $76,892 for test. The test recorded 15,637 purchases across all 30 dates. If x represents the missing control purchase count, its full-period total is 15,161 + x.

| Hypothetical control purchases on 5 August | Control purchases | Test purchases |
| --- | ---: | ---: |
| 0 | 15,161 | 15,637 |
| 476 | 15,637 | 15,637 |
| 1,000 | 16,161 | 15,637 |

The purchase totals tie at x = 476. At that point the cost per recorded purchase would be $4.39 for control and $4.92 for test.

Even at x = 0, the control cost is approximately $4.53, below the test cost of $4.92. Since the control cost decreases as x increases, no nonnegative missing purchase count can reverse the cost ranking under these assumptions. The interactive scenario compares counts from zero to 1,000; the algebraic conclusion applies to any nonnegative count.

This does not recover the missing observation. The scenario is kept separate from the primary matched-day analysis.

## Run locally

Use Python 3.11.

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python campaign_analysis.py
python campaign_report.py
```

Open `results/report.html` in a browser. The report works offline and requires no server.

| File | Purpose |
| --- | --- |
| `campaign_analysis.py` | Input validation, matched dates and campaign totals |
| `campaign_study.py` | Purchase-gap decomposition, omission and missing-day analysis |
| `campaign_report.py` | Offline interactive report |
| `results/summary.json` | Matched-day results and source fingerprints |
| `results/study.json` | Daily values and sensitivity results |

The [exploratory notebook](AB%20Testing/A_B_Testing.ipynb) uses a different treatment of missing values. The reported findings above use the matched-date Python pipeline. The [automated validation](https://github.com/LeonardLeo/AB-Testing-and-Campaign-Performance-Analysis/actions/runs/47960443645) includes 19 Python tests and browser checks at desktop and mobile widths. The screenshots were captured during that run.

## Limitations

Although the files use control and test labels, they contain no information about random allocation, audience overlap or the attribution of purchases to advertising. A user-level significance test or causal conclusion is therefore not supported. The data also lacks revenue and margins, so return on advertising spend and profitability cannot be estimated. The original data provider and redistribution terms remain unverified.
