# GlowCart — Paid Marketing Efficiency, Campaign Optimization & Budget Allocation

**Portfolio project | July–September 2026**  
**Business:** Fictional Indian D2C skincare and personal-care brand  
**Channels:** Google Ads and Meta Ads  
**Tools:** Python, Excel and Power BI  
**Data:** Synthetic portfolio dataset; not actual company records

## 1. Project overview

GlowCart is an end-to-end marketing analytics project examining paid advertising performance, campaign efficiency, customer acquisition, website outcomes, refunds and a retargeting experiment. The analysis covers 1 July to 30 September 2026.

The objective is to help management understand which campaigns merit investigation, how Google Ads and Meta Ads compare, where the available session-to-order funnel stands, and how a cautious next-month budget test could be designed.

## 2. Business problem

GlowCart invests in Google Ads and Meta Ads but lacks a unified view of advertising spend, attributed revenue, customer acquisition, website sessions and refunds. Management needs evidence to:
- Compare channel and campaign efficiency.
- Identify campaigns with weak or relatively strong historical performance.
- Understand budget utilization.
- Examine the available paid-session-to-order funnel.
- Compare acquisition channels and customer segments.
- Interpret retargeting treatment and holdout results.
- Develop a controlled budget-allocation scenario.

## 3. Dataset

Nine CSV tables, **227,073 rows in total**:

| Table | Purpose |
|---|---|
| Ad_Campaigns | Campaign master, channel, objective, dates and allocated budget |
| Ad_Performance | Impressions, clicks, spend and platform-reported results |
| Campaign_Attribution | Attributed channel, campaign, order and revenue |
| Customers | Customer master, segment and acquisition details |
| Experiment_Assignments | Retargeting assignment, eligibility, exposure and experiment dates |
| Orders | Order date, status, customer, session and revenue |
| Order_Items | Product-level quantity, selling price and cost |
| Refunds | Refund amount, date, reason and status |
| Website_Sessions | Session date, source, medium, device, campaign and conversion flag |

## 4. Technology

- **Python:** ingestion, validation, EDA, campaign/channel analysis, experiment analysis and budget scenario.
- **Excel:** supporting data inspection and review.
- **Power BI:** data model, DAX measures, slicers, KPI cards and dashboard.
- SQL Server is not part of this project's finalized stack.

## 5. Workflow

1. Import nine CSV files.
2. Validate primary keys and foreign keys.
3. Validate data types and dates.
4. Test business rules and financial reconciliations.
5. Produce a final data-quality report.
6. Analyze channel performance.
7. Analyze campaign performance.
8. Analyze the marketing funnel.
9. Evaluate retargeting treatment and holdout.
10. Build a budget optimization scenario.
11. Develop a three-page Power BI dashboard.

Recorded validation outcomes: five primary-key checks passed; ten foreign-key checks reported zero orphan references; date checks reported zero invalid dates while retaining legitimate missing acquisition dates; ten business-rule checks passed; final data-quality report recorded 51 passed checks and zero failed records.

## 6. Key results

### Channel comparison

| Metric | Google Ads | Meta Ads |
|---|---:|---:|
| Impressions | 59,633,721 | 62,694,792 |
| Clicks | 1,984,844 | 1,491,623 |
| Spend | ₹42,293,692.60 | ₹24,479,262.54 |
| Platform conversions | 8,221 | 8,297 |
| Platform-reported revenue | ₹11,146,343.57 | ₹11,305,097.29 |
| CTR | 3.33% | 2.38% |
| CPC | ₹21.31 | ₹16.41 |
| Platform conversion rate | 0.41% | 0.56% |
| ROAS | 0.26 | 0.46 |

Meta Ads was relatively stronger on CPC, platform conversion rate and ROAS. Google Ads generated more clicks and had a higher CTR. Both channels had ROAS below 1.0.

### Campaign performance

- Stronger relative campaigns included C041 (ROAS ~0.982), C034 (~0.974), C052 (~0.867) and C057 (~0.844).
- Weaker relative campaigns included C010 (~0.156), C006 (~0.184) and C018 (~0.187).
- All 60 campaigns had ROAS below 1.0.

### Funnel

| Stage | Count |
|---|---:|
| Ad clicks | 3,476,467 |
| Paid sessions | 54,594 |
| Sessions associated with orders | 17,638 |
| Delivered attributed orders | 16,518 |

There is no click identifier linking individual ad clicks to website sessions. Therefore, the clicks-to-sessions transition is not a verified click-to-session journey. Session conversion and delivered attributed orders are not interchangeable populations.

### Retargeting experiment

| Metric | Treatment | Holdout |
|---|---:|---:|
| Assigned customers | 3,997 | 3,996 |
| Delivered customer rate | 54.02% | 55.01% |
| Revenue per assigned customer | ₹1,102.33 | ₹1,146.01 |

Two-proportion test: z = -0.8883, p = 0.3744. Welch t-test on customer-level revenue: t = -1.2993, p = 0.1939. The observed differences were not statistically significant at conventional thresholds. This does not prove retargeting has no effect.

### Budget analysis

- Quarterly allocated budget: ₹72,214,710.10
- Quarterly advertising spend: ₹66,772,955.14
- Unspent budget: ₹5,441,754.96
- Attributed revenue: ₹22,451,440.86
- Overall ROAS: approximately 0.336
- Overall CAC: approximately ₹4,334.78
- Budget utilization: approximately 92.46%

A scenario transferred 10% of the bottom-tier budget to the top tier while holding the assumed monthly budget constant at approximately ₹24.07M. This is a hypothetical controlled-test scenario, not a forecast or proven optimal allocation. It assumes quarterly allocations are divided evenly by three.

## 7. Power BI report

### Page 1 — Executive Marketing Overview
Spend, attributed revenue, ROAS, CTR, CPC, CAC, monthly trend, channel comparison, allocated budget versus spend, ROAS by channel and channel summary.

### Page 2 — Campaign Performance
Campaign slicers and KPIs, top/bottom campaigns by ROAS, campaign spend versus attributed revenue scatter plot, budget utilization and campaign detail matrix.

### Page 3 — Customer & Funnel Insights
Customer KPIs, paid marketing funnel, customer segment distribution, acquisition by channel, retargeting treatment versus holdout and processed refunds by acquisition channel.

## 8. Metric definitions

- **CTR:** Clicks ÷ impressions.
- **CPC:** Advertising spend ÷ clicks.
- **Platform conversion rate:** Platform-reported conversions ÷ clicks.
- **ROAS:** Attributed revenue ÷ advertising spend.
- **CAC:** Advertising spend ÷ new customers associated with acquisition campaigns.
- **Budget utilization:** Advertising spend ÷ allocated budget.
- **Delivered customer rate:** Experiment customers with at least one delivered order after assignment and within the experiment period ÷ assigned customers.
- **Processed refund amount:** Sum of refund amounts with status `Processed`.

## 9. Recommendations

1. Investigate weaker campaigns by reviewing audience, creative, placements, objective and landing-page experience.
2. Test gradual budget increases on stronger campaigns; monitor marginal ROAS and CAC.
3. Validate contribution margin, discounts, shipping, refunds and operating costs before making profitability claims.
4. Improve click-to-session measurement using consistent click IDs and campaign parameters.
5. Design future retargeting tests with documented random assignment, exposure tracking, adequate sample size and pre-defined success metrics.
6. Compare refund amounts with order volumes and customer mix; absolute refund amount alone is not a refund rate.

## 10. Limitations

- This is a synthetic portfolio dataset for a fictional business.
- Attribution is not proof of incrementality or causation.
- ROAS is a revenue-to-ad-spend ratio, not profit.
- Click-level linkage to sessions is unavailable.
- Three months of data cannot establish long-term customer lifetime value or retention.
- Experiment conclusions depend on assignment quality, compliance, exposure measurement and statistical power.
- The budget scenario is hypothetical; future results may differ.
- Power BI relationship paths and slicer interactions must be tested to avoid ambiguity and double counting.

## 11. Repository structure

```text
GlowCart/
├── Dataset/                 # Nine source CSV files
├── Python/                  # Validation and analysis scripts (01–12)
├── PowerBI/
│   └── GlowCart_Dashboard.pbix
├── Documentation/
│   └── GlowCart_Project_Documentation.docx
└── README.md
```

Adjust filenames and folder paths to match the final local project directory.

## 12. Reproduction

1. Place the nine CSV files in `Dataset/`.
2. Install the Python packages imported by the project scripts (typically pandas, numpy and scipy; confirm against the scripts).
3. Update local dataset paths if required.
4. Run validation scripts in numerical order.
5. Run analysis scripts in numerical order.
6. Open the Power BI file and refresh its sources using local paths.
7. Verify data types, relationship cardinality, filter direction, slicer interactions and KPI totals before publishing.

## Portfolio statement

GlowCart demonstrates an end-to-end marketing analytics workflow using Python, Excel and Power BI—from data-quality validation and campaign analysis to experiment evaluation, budget scenario planning and executive dashboard reporting.
