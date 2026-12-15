
import pandas as pd
import numpy as np
from pathlib import Path

# ==========================================
# TASK 8: FINANCIAL & CALCULATION VALIDATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Dataset"

# Load datasets
ad_campaigns = pd.read_csv(DATA_DIR / "Ad_Campaigns.csv")
ad_performance = pd.read_csv(DATA_DIR / "Ad_Performance.csv")
campaign_attribution = pd.read_csv(
    DATA_DIR / "Campaign_Attribution.csv"
)
orders = pd.read_csv(DATA_DIR / "Orders.csv")
order_items = pd.read_csv(DATA_DIR / "Order_Items.csv")
refunds = pd.read_csv(DATA_DIR / "Refunds.csv")

TOLERANCE = 0.01

print("=" * 75)
print("GLOWCART FINANCIAL VALIDATION")
print("=" * 75)

# ==========================================
# 1. ADVERTISING SPEND VS ALLOCATED BUDGET
# ==========================================

print("\n1. ADVERTISING SPEND VS ALLOCATED BUDGET")

campaign_spend = (
    ad_performance.groupby("campaign_id")[
        "advertising_spend_inr"
    ].sum()
)

budget_check = ad_campaigns[
    ["campaign_id", "allocated_budget_inr"]
].copy()

budget_check["actual_spend_inr"] = (
    budget_check["campaign_id"].map(campaign_spend)
)

budget_check["budget_difference_inr"] = (
    budget_check["allocated_budget_inr"]
    - budget_check["actual_spend_inr"]
)

budget_check["budget_status"] = np.where(
    budget_check["actual_spend_inr"]
    > budget_check["allocated_budget_inr"] + TOLERANCE,
    "OVER BUDGET",
    "WITHIN BUDGET"
)

print("Total Allocated Budget:",
      round(budget_check["allocated_budget_inr"].sum(), 2))

print("Total Advertising Spend:",
      round(budget_check["actual_spend_inr"].sum(), 2))

print("Campaigns Over Budget:",
      (budget_check["budget_status"] == "OVER BUDGET").sum())

# ==========================================
# 2. PLATFORM REVENUE VS ATTRIBUTED REVENUE
# ==========================================

print("\n2. PLATFORM VS ATTRIBUTED REVENUE RECONCILIATION")

ad_performance["report_date"] = pd.to_datetime(
    ad_performance["report_date"]
)

campaign_attribution["order_date"] = pd.to_datetime(
    campaign_attribution["order_date"]
)

# Platform conversions and revenue are compared
# against delivered orders attributed to each campaign/date.
delivered_attribution = campaign_attribution[
    (campaign_attribution["order_status"] == "Delivered")
    & (campaign_attribution["campaign_id"].notna())
].copy()

attributed_daily = (
    delivered_attribution.groupby(
        ["campaign_id", "order_date"]
    )
    .agg(
        attributed_conversions=("order_id", "nunique"),
        attributed_revenue_inr=("attributed_revenue_inr", "sum")
    )
    .reset_index()
)

platform_comparison = ad_performance.merge(
    attributed_daily,
    left_on=["campaign_id", "report_date"],
    right_on=["campaign_id", "order_date"],
    how="left"
)

platform_comparison["attributed_conversions"] = (
    platform_comparison["attributed_conversions"].fillna(0)
)

platform_comparison["attributed_revenue_inr"] = (
    platform_comparison["attributed_revenue_inr"].fillna(0)
)

conversion_mismatch = (
    platform_comparison["platform_reported_conversions"]
    != platform_comparison["attributed_conversions"]
)

revenue_difference = (
    platform_comparison["platform_reported_revenue_inr"]
    - platform_comparison["attributed_revenue_inr"]
).abs()

revenue_mismatch = revenue_difference > TOLERANCE

print("Daily Campaign Records:",
      len(platform_comparison))

print("Conversion Mismatches:",
      conversion_mismatch.sum())

print("Revenue Mismatches:",
      revenue_mismatch.sum())

# ==========================================
# 3. ORDER REVENUE VS ORDER ITEM VALUE
# ==========================================

print("\n3. ORDER REVENUE VS ORDER ITEM RECONCILIATION")

order_items["calculated_item_revenue_inr"] = (
    order_items["quantity"]
    * order_items["selling_price_inr"]
)

item_revenue = (
    order_items.groupby("order_id")[
        "calculated_item_revenue_inr"
    ].sum()
)

order_comparison = orders[
    ["order_id", "gross_revenue_inr"]
].copy()

order_comparison["item_revenue_inr"] = (
    order_comparison["order_id"].map(item_revenue)
)

order_comparison["item_revenue_inr"] = (
    order_comparison["item_revenue_inr"].fillna(0)
)

order_comparison["revenue_difference_inr"] = (
    order_comparison["gross_revenue_inr"]
    - order_comparison["item_revenue_inr"]
).abs()

item_mismatches = (
    order_comparison["revenue_difference_inr"] > TOLERANCE
)

print("Total Orders:", len(order_comparison))

print("Order Item Revenue Mismatches:",
      item_mismatches.sum())

print("Total Gross Revenue:",
      round(orders["gross_revenue_inr"].sum(), 2))

print("Total Calculated Item Revenue:",
      round(order_comparison["item_revenue_inr"].sum(), 2))

# ==========================================
# 4. PROCESSED REFUNDS VS ORDER REVENUE
# ==========================================

print("\n4. PROCESSED REFUND VALIDATION")

processed_refunds = refunds[
    refunds["refund_status"] == "Processed"
].copy()

processed_refund_by_order = (
    processed_refunds.groupby("order_id")[
        "refund_amount_inr"
    ].sum()
)

refund_comparison = orders[
    ["order_id", "net_revenue_inr"]
].copy()

refund_comparison["processed_refund_inr"] = (
    refund_comparison["order_id"].map(
        processed_refund_by_order
    ).fillna(0)
)

excessive_refunds = (
    refund_comparison["processed_refund_inr"]
    > refund_comparison["net_revenue_inr"] + TOLERANCE
)

print("Processed Refund Records:",
      len(processed_refunds))

print("Total Processed Refund Amount:",
      round(processed_refunds["refund_amount_inr"].sum(), 2))

print("Orders With Processed Refunds Exceeding Net Revenue:",
      excessive_refunds.sum())

# ==========================================
# 5. REFUND STATUS AND AMOUNT ANALYSIS
# ==========================================

print("\n5. REFUND STATUS SUMMARY")

refund_summary = (
    refunds.groupby("refund_status")
    .agg(
        refund_records=("refund_id", "count"),
        total_refund_amount=("refund_amount_inr", "sum")
    )
    .reset_index()
)

print(refund_summary.to_string(index=False))

# ==========================================
# 6. CAMPAIGN-LEVEL FINANCIAL RECONCILIATION
# ==========================================

print("\n6. CAMPAIGN-LEVEL FINANCIAL RECONCILIATION")

campaign_revenue = (
    delivered_attribution.groupby("campaign_id")[
        "attributed_revenue_inr"
    ].sum()
)

campaign_financials = ad_campaigns[
    ["campaign_id", "marketing_channel", "allocated_budget_inr"]
].copy()

campaign_financials["advertising_spend_inr"] = (
    campaign_financials["campaign_id"].map(campaign_spend)
)

campaign_financials["attributed_revenue_inr"] = (
    campaign_financials["campaign_id"]
    .map(campaign_revenue).fillna(0)
)

campaign_financials["ROAS"] = np.where(
    campaign_financials["advertising_spend_inr"] > 0,
    campaign_financials["attributed_revenue_inr"]
    / campaign_financials["advertising_spend_inr"],
    np.nan
)

print("Campaigns Analysed:",
      campaign_financials["campaign_id"].nunique())

print("\nSample Campaign Financial Results:")

print(
    campaign_financials.head(10).to_string(index=False)
)

# ==========================================
# FINAL VALIDATION SUMMARY
# ==========================================

print("\n" + "=" * 75)
print("FINANCIAL VALIDATION SUMMARY")
print("=" * 75)

print("Campaigns Over Budget:",
      (budget_check["budget_status"] == "OVER BUDGET").sum())

print("Platform Conversion Mismatches:",
      conversion_mismatch.sum())

print("Platform Revenue Mismatches:",
      revenue_mismatch.sum())

print("Order Item Revenue Mismatches:",
      item_mismatches.sum())

print("Excessive Processed Refund Cases:",
      excessive_refunds.sum())

print("\nFinancial Validation Completed!")
