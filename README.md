# A/B Testing: Advertising Campaign Performance

A campaign can attract more people to a website without generating more purchases. That is what makes these two advertising campaigns interesting to compare. The test campaign generated more website clicks in August 2019, but the control campaign recorded more purchases while spending less. I used Python to work through the daily campaign data and understand where those differences occurred.

![Website clicks, purchases and cost per purchase for both campaigns](docs/campaign-performance.svg)

## Dataset

The [control campaign](AB%20Testing/control_group.csv) and [test campaign](AB%20Testing/test_group.csv) files each contain 30 days of advertising activity, from 1 to 30 August 2019. The original provider and licensing terms are not specified in the files.

| Field | Meaning |
| --- | --- |
| Campaign Name | Control or test campaign |
| Date | Day on which the activity was recorded |
| Spend [USD] | Daily advertising expenditure in US dollars |
| Impressions | Number of advert displays |
| Reach | Reported audience reach for the day |
| Website Clicks | Recorded clicks through to the website |
| Searches | Recorded searches |
| View Content | Recorded content views |
| Add to Cart | Recorded additions to cart |
| Purchase | Recorded purchases |

The figures describe daily activity, not individual customer journeys. For example, someone who sees an advert on several days could contribute to reach on each of those days. Summed reach should not be interpreted as the number of unique people reached over the month.

## Preparing the data

On 5 August, the control campaign has an advertising spend of $1,835 but no recorded activity counts. I left those counts missing rather than replacing them with averages, since we do not know how many purchases or clicks actually occurred that day. For a fair comparison of the observed records, I excluded 5 August from both campaigns. The remaining 29 dates are present in both files.

The Python loader checks the columns, date format, campaign name, duplicate dates and numeric values. Counts must be whole, non-negative numbers. The output also includes SHA-256 fingerprints, which identify the exact CSV files used for the analysis.

## Campaign performance

| Measure | Control | Test |
| --- | ---: | ---: |
| Spending | $66,818 | $74,595 |
| Impressions | 3,177,233 | 2,123,249 |
| Website clicks | 154,303 | 175,107 |
| Searches | 64,418 | 70,463 |
| Content views | 56,370 | 54,882 |
| Additions to cart | 37,700 | 25,490 |
| Purchases | 15,161 | 14,869 |
| Clicks per impression | 4.86% | 8.25% |
| Purchases per click | 9.83% | 8.49% |
| Cost per click | $0.43 | $0.43 |
| Cost per purchase | $4.41 | $5.02 |

The test campaign received 20,804 more clicks even though it had just over a million fewer impressions. Its click rate was considerably higher, but that advantage did not carry through to purchases.

For cost efficiency, the control campaign performed better on the observed dates. It spent $7,777 less and recorded 292 more purchases. Each recorded purchase cost about 61 cents less than in the test campaign.

### Calculating the ratios

I divided the total clicks by total impressions to calculate the click rate. Using the campaign totals gives more weight to days when there were more impressions than simply taking an average of daily click rates.

The same approach is used for purchases per click and cost per purchase. For example, the control campaign's cost per purchase is $66,818 divided by 15,161 purchases, or approximately $4.41. These are ratios of recorded events, not individual-customer conversion probabilities.

### Does a single day change the result?

The test campaign recorded more purchases on 16 of the matched dates, fewer on 12, and the same number on one. Its median daily difference was 16 additional purchases, even though its total was lower.

To see how sensitive the overall comparison was to a single date, I repeated it 29 times, leaving out a different date each time. The difference in total purchases (test minus control) ranged from -723 to +263. The difference in cost per purchase remained positive, ranging from $0.36 to $0.77. The purchase ranking therefore depends on which dates are included, while the control campaign's lower cost per purchase was consistent across these checks.

This is a descriptive sensitivity analysis, not a confidence interval or significance test.

## Running the analysis

From the repository root, use Python 3.11:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
python campaign_analysis.py
python visualise.py results/summary.json --output results/campaign-performance.svg
```

The scripts use Python's standard library. Pytest is only needed for the tests. The analysis produces a JSON file containing the totals, ratios, matched and excluded dates, daily purchase counts, file fingerprints and sensitivity results. The visualisation script produces an SVG chart from that file.

The [original notebook](AB%20Testing/A_B_Testing.ipynb) contains additional exploratory charts. Its missing-value treatment differs from the matched-date approach used in the results above.

## What the data cannot tell us

Although the campaigns are labelled control and test, the files do not describe how people were allocated to them. They do not establish random assignment, independent observations, audience overlap or purchase attribution. Without that information, a conventional user-level A/B significance test would be misleading. The comparison describes the observed campaign performance rather than proving that a particular advert caused an improvement.

The results also exclude a day with incomplete data, so they are not complete monthly totals. Revenue and product margins are absent, which means the return on advertising spend and profitability cannot be calculated.

## Repository structure

```text
AB Testing/                 Original notebook and campaign CSVs
campaign_analysis.py        Input validation, metrics and sensitivity analysis
visualise.py                SVG chart generation
test_campaign_analysis.py   Automated tests
docs/                       Campaign performance chart
requirements-dev.txt        Test dependencies
```

The [full-data analysis workflow](https://github.com/LeonardLeo/ABTesting/actions/runs/47653282689) records the numerical results and automated test output. The published chart is checked against the Python output in the test suite.
