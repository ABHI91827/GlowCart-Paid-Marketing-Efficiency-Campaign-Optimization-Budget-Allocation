
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================================
# GLOWCART - BUDGET OPTIMIZATION & BUSINESS RECOMMENDATIONS
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "GlowCart_Campaign_Performance.csv"

# Scenario assumptions
TRANSFER_PERCENT = 0.10
QUARTER_MONTHS = 3

# ----------------------------------------------------------
# 1. LOAD CAMPAIGN PERFORMANCE DATA
# ----------------------------------------------------------

df = pd.read_csv(INPUT_FILE)

print("=" * 75)
print("GLOWCART - BUDGET OPTIMIZATION ANALYSIS")
print("=" * 75)

required_columns = [
    "campaign_id",
    "campaign_name",
    "marketing_channel",
    "advertising_spend_inr",
    "attributed_revenue_inr",
    "allocated_budget_inr",
    "new_customers",
    "ROAS",
    "CAC_inr",
    "CTR_pct",
    "Conversion_Rate_pct",
    "Budget_Utilization_pct"
]

for col in required_columns:
    if col not in df.columns:
        raise ValueError(f"Missing required column: {col}")

if df["campaign_id"].duplicated().any():
    raise ValueError("Duplicate campaign IDs found.")

if df[required_columns].isna().any().any():
    raise ValueError(
        "Missing values found in required campaign metrics. "
        "Investigate before proceeding."
    )

print("\n1. DATA VALIDATION")
print("-" * 75)

print("Total campaigns:", len(df))
print("Unique campaign IDs:", df["campaign_id"].nunique())

# ----------------------------------------------------------
# 2. PREPARE FINANCIAL METRICS
# ----------------------------------------------------------

numeric_columns = [
    "advertising_spend_inr",
    "attributed_revenue_inr",
    "allocated_budget_inr",
    "new_customers",
    "ROAS",
    "CAC_inr",
    "CTR_pct",
    "Conversion_Rate_pct",
    "Budget_Utilization_pct"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

if df[numeric_columns].isna().any().any():
    raise ValueError("Invalid numeric values found.")

if (
    (df["advertising_spend_inr"] < 0).any()
    or (df["allocated_budget_inr"] < 0).any()
    or (df["attributed_revenue_inr"] < 0).any()
):
    raise ValueError("Negative financial values found.")

if (df["new_customers"] < 0).any():
    raise ValueError("Negative customer counts found.")

# Recalculate ROAS and CAC to validate existing metrics
df["Calculated_ROAS"] = (
    df["attributed_revenue_inr"]
    / df["advertising_spend_inr"].replace(0, np.nan)
)

df["Calculated_CAC_inr"] = (
    df["advertising_spend_inr"]
    / df["new_customers"].replace(0, np.nan)
)

print("\nROAS validation difference:")
print(
    (
        df["ROAS"] - df["Calculated_ROAS"]
    ).abs().max()
)

print("\nCAC validation difference:")
print(
    (
        df["CAC_inr"] - df["Calculated_CAC_inr"]
    ).abs().max()
)

# ----------------------------------------------------------
# 3. OVERALL ADVERTISING PERFORMANCE
# ----------------------------------------------------------

print("\n2. OVERALL ADVERTISING PERFORMANCE")
print("-" * 75)

total_spend = df["advertising_spend_inr"].sum()
total_revenue = df["attributed_revenue_inr"].sum()
total_budget = df["allocated_budget_inr"].sum()
total_customers = df["new_customers"].sum()

overall_roas = (
    total_revenue / total_spend
    if total_spend > 0 else np.nan
)

overall_cac = (
    total_spend / total_customers
    if total_customers > 0 else np.nan
)

unspent_budget = total_budget - total_spend

print(f"Total allocated quarterly budget: Rs. {total_budget:,.2f}")
print(f"Total quarterly advertising spend: Rs. {total_spend:,.2f}")
print(f"Total attributed revenue: Rs. {total_revenue:,.2f}")
print(f"Total unspent budget: Rs. {unspent_budget:,.2f}")
print(f"Overall ROAS: {overall_roas:.4f}")
print(f"Overall CAC: Rs. {overall_cac:,.2f}")

print(
    "Revenue minus advertising spend: "
    f"Rs. {total_revenue - total_spend:,.2f}"
)

if (df["ROAS"] < 1).all():
    print(
        "\nFinding: All campaigns have ROAS below 1."
    )
    print(
        "Attributed revenue is lower than advertising spend "
        "for every campaign."
    )

# ----------------------------------------------------------
# 4. CHANNEL-WISE BUDGET PERFORMANCE
# ----------------------------------------------------------

print("\n3. CHANNEL-WISE PERFORMANCE")
print("-" * 75)

channel_summary = df.groupby(
    "marketing_channel"
).agg(
    Campaigns=("campaign_id", "nunique"),
    Allocated_Budget=("allocated_budget_inr", "sum"),
    Advertising_Spend=("advertising_spend_inr", "sum"),
    Attributed_Revenue=("attributed_revenue_inr", "sum"),
    New_Customers=("new_customers", "sum")
).reset_index()

channel_summary["ROAS"] = (
    channel_summary["Attributed_Revenue"]
    / channel_summary["Advertising_Spend"]
)

channel_summary["CAC_inr"] = (
    channel_summary["Advertising_Spend"]
    / channel_summary["New_Customers"]
)

channel_summary["Budget_Utilization_pct"] = (
    channel_summary["Advertising_Spend"]
    / channel_summary["Allocated_Budget"]
) * 100

print(channel_summary.round(2).to_string(index=False))

# ----------------------------------------------------------
# 5. RANK CAMPAIGNS BY ROAS
# ----------------------------------------------------------

print("\n4. CAMPAIGN PERFORMANCE RANKING")
print("-" * 75)

df = df.sort_values(
    ["ROAS", "CAC_inr"],
    ascending=[False, True]
).reset_index(drop=True)

df["ROAS_Rank"] = np.arange(1, len(df) + 1)

number_of_campaigns = len(df)
tier_size = int(np.ceil(number_of_campaigns * 0.25))

df["Performance_Tier"] = "Middle 50%"

df.loc[
    df.index < tier_size,
    "Performance_Tier"
] = "Top 25%"

df.loc[
    df.index >= number_of_campaigns - tier_size,
    "Performance_Tier"
] = "Bottom 25%"

print(
    df[
        [
            "campaign_id",
            "marketing_channel",
            "advertising_spend_inr",
            "attributed_revenue_inr",
            "ROAS",
            "CAC_inr",
            "Performance_Tier"
        ]
    ].round(2).to_string(index=False)
)

# ----------------------------------------------------------
# 6. SUMMARIZE PERFORMANCE TIERS
# ----------------------------------------------------------

print("\n5. PERFORMANCE TIER SUMMARY")
print("-" * 75)

tier_summary = df.groupby(
    "Performance_Tier"
).agg(
    Campaigns=("campaign_id", "nunique"),
    Allocated_Budget=("allocated_budget_inr", "sum"),
    Advertising_Spend=("advertising_spend_inr", "sum"),
    Attributed_Revenue=("attributed_revenue_inr", "sum"),
    New_Customers=("new_customers", "sum")
).reset_index()

tier_summary["ROAS"] = (
    tier_summary["Attributed_Revenue"]
    / tier_summary["Advertising_Spend"]
)

tier_summary["CAC_inr"] = (
    tier_summary["Advertising_Spend"]
    / tier_summary["New_Customers"]
)

print(tier_summary.round(2).to_string(index=False))

# ----------------------------------------------------------
# 7. IDENTIFY CAMPAIGNS FOR REVIEW
# ----------------------------------------------------------

print("\n6. CAMPAIGNS FOR MANAGEMENT REVIEW")
print("-" * 75)

top_campaigns = df[
    df["Performance_Tier"] == "Top 25%"
].copy()

bottom_campaigns = df[
    df["Performance_Tier"] == "Bottom 25%"
].copy()

print("\nRelatively stronger campaigns:")
print(
    top_campaigns[
        [
            "campaign_id",
            "campaign_name",
            "marketing_channel",
            "ROAS",
            "CAC_inr"
        ]
    ].round(2).to_string(index=False)
)

print("\nRelatively weaker campaigns:")
print(
    bottom_campaigns[
        [
            "campaign_id",
            "campaign_name",
            "marketing_channel",
            "ROAS",
            "CAC_inr"
        ]
    ].round(2).to_string(index=False)
)

# ----------------------------------------------------------
# 8. CREATE MONTHLY PLANNING BASELINE
# ----------------------------------------------------------

print("\n7. MONTHLY BUDGET PLANNING BASELINE")
print("-" * 75)

# Existing allocations cover July, August and September.
# Divide by three to create a simple monthly baseline.

df["Current_Monthly_Budget_inr"] = (
    df["allocated_budget_inr"] / QUARTER_MONTHS
)

monthly_budget = df["Current_Monthly_Budget_inr"].sum()

print(
    f"Current monthly planning budget: "
    f"Rs. {monthly_budget:,.2f}"
)

# ----------------------------------------------------------
# 9. SIMULATE A CAUTIOUS BUDGET REALLOCATION
# ----------------------------------------------------------

print("\n8. PROPOSED BUDGET REALLOCATION SCENARIO")
print("-" * 75)

df["Proposed_Monthly_Budget_inr"] = (
    df["Current_Monthly_Budget_inr"]
)

bottom_mask = (
    df["Performance_Tier"] == "Bottom 25%"
)

top_mask = (
    df["Performance_Tier"] == "Top 25%"
)

# Calculate the amount transferred from the bottom tier.
bottom_budget = df.loc[
    bottom_mask,
    "Current_Monthly_Budget_inr"
].sum()

transfer_amount = (
    bottom_budget * TRANSFER_PERCENT
)

# Reduce each bottom-tier campaign proportionally.
df.loc[
    bottom_mask,
    "Proposed_Monthly_Budget_inr"
] *= (1 - TRANSFER_PERCENT)

# Distribute the transferred amount to top-tier campaigns
# in proportion to their historical ROAS.
top_weights = df.loc[top_mask, "ROAS"].clip(lower=0)

if top_weights.sum() <= 0:
    raise ValueError(
        "Cannot distribute budget because top-tier ROAS weights are zero."
    )

top_weights = top_weights / top_weights.sum()

df.loc[
    top_mask,
    "Proposed_Monthly_Budget_inr"
] += (
    transfer_amount * top_weights
)

df["Budget_Change_inr"] = (
    df["Proposed_Monthly_Budget_inr"]
    - df["Current_Monthly_Budget_inr"]
)

df["Budget_Change_Percent"] = np.where(
    df["Current_Monthly_Budget_inr"] > 0,
    (
        df["Budget_Change_inr"]
        / df["Current_Monthly_Budget_inr"]
    ) * 100,
    0
)

proposed_total_budget = (
    df["Proposed_Monthly_Budget_inr"].sum()
)

print(f"Bottom-tier monthly budget: Rs. {bottom_budget:,.2f}")
print(
    f"Budget transferred: Rs. {transfer_amount:,.2f}"
)
print(
    f"Proposed monthly budget: Rs. {proposed_total_budget:,.2f}"
)

print(
    "Budget conservation difference: Rs. "
    f"{proposed_total_budget - monthly_budget:,.6f}"
)

# ----------------------------------------------------------
# 10. CAMPAIGN-LEVEL PROPOSED ALLOCATION
# ----------------------------------------------------------

print("\n9. CAMPAIGN-LEVEL PROPOSED ALLOCATION")
print("-" * 75)

allocation = df[
    [
        "campaign_id",
        "campaign_name",
        "marketing_channel",
        "Performance_Tier",
        "ROAS",
        "CAC_inr",
        "Current_Monthly_Budget_inr",
        "Proposed_Monthly_Budget_inr",
        "Budget_Change_inr",
        "Budget_Change_Percent"
    ]
].copy()

allocation = allocation.sort_values(
    "Proposed_Monthly_Budget_inr",
    ascending=False
)

print(allocation.round(2).to_string(index=False))

# ----------------------------------------------------------
# 11. CHANNEL-LEVEL PROPOSED ALLOCATION
# ----------------------------------------------------------

print("\n10. CHANNEL-LEVEL PROPOSED ALLOCATION")
print("-" * 75)

channel_allocation = allocation.groupby(
    "marketing_channel"
).agg(
    Current_Monthly_Budget=(
        "Current_Monthly_Budget_inr", "sum"
    ),
    Proposed_Monthly_Budget=(
        "Proposed_Monthly_Budget_inr", "sum"
    ),
    Budget_Change=("Budget_Change_inr", "sum")
).reset_index()

channel_allocation["Budget_Change_Percent"] = (
    channel_allocation["Budget_Change"]
    / channel_allocation["Current_Monthly_Budget"]
) * 100

print(channel_allocation.round(2).to_string(index=False))

# ----------------------------------------------------------
# 12. MANAGEMENT RECOMMENDATIONS
# ----------------------------------------------------------

print("\n11. MANAGEMENT RECOMMENDATIONS")
print("-" * 75)

print("1. All campaigns should be reviewed because ROAS is below 1.")

print(
    "2. Investigate the relatively stronger campaigns "
    "before considering additional investment."
)

print(
    "3. Review the bottom 25% campaigns for targeting, "
    "creative, audience and landing-page issues."
)

print(
    "4. Treat the proposed reallocation as a controlled test, "
    "not a guaranteed performance improvement."
)

print(
    "5. Validate product margins, attribution and incremental "
    "revenue before scaling any campaign."
)

print(
    "6. Do not assume that attributed revenue minus ad spend "
    "equals company profit."
)

# ----------------------------------------------------------
# 13. EXPORT OUTPUT FILES
# ----------------------------------------------------------

df.to_csv(
    BASE_DIR / "GlowCart_Budget_Optimization_Analysis.csv",
    index=False
)

allocation.to_csv(
    BASE_DIR / "GlowCart_Proposed_Campaign_Budget.csv",
    index=False
)

channel_allocation.to_csv(
    BASE_DIR / "GlowCart_Proposed_Channel_Budget.csv",
    index=False
)

tier_summary.to_csv(
    BASE_DIR / "GlowCart_Performance_Tier_Summary.csv",
    index=False
)

print("\n" + "=" * 75)
print("BUDGET OPTIMIZATION ANALYSIS COMPLETED")
print("=" * 75)

print("Files generated:")
print("1. GlowCart_Budget_Optimization_Analysis.csv")
print("2. GlowCart_Proposed_Campaign_Budget.csv")
print("3. GlowCart_Proposed_Channel_Budget.csv")
print("4. GlowCart_Performance_Tier_Summary.csv")
