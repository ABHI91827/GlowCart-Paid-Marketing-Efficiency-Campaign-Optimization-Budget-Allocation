
import pandas as pd
from pathlib import Path

# ==========================================
# TASK 8: BUSINESS RULE VALIDATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Dataset"

# Load datasets
ad_campaigns = pd.read_csv(DATA_DIR / "Ad_Campaigns.csv")
ad_performance = pd.read_csv(DATA_DIR / "Ad_Performance.csv")
orders = pd.read_csv(DATA_DIR / "Orders.csv")
order_items = pd.read_csv(DATA_DIR / "Order_Items.csv")
refunds = pd.read_csv(DATA_DIR / "Refunds.csv")

# Store validation results
results = []

def check_rule(rule_name, failed_records):

    status = "PASS" if failed_records == 0 else "INVESTIGATE"

    results.append({
        "Business Rule": rule_name,
        "Failed Records": int(failed_records),
        "Status": status
    })

    print(f"\nRule: {rule_name}")
    print("Failed Records:", failed_records)
    print("Status:", status)


print("=" * 70)
print("BUSINESS RULE VALIDATION")
print("=" * 70)

# ==========================================
# 1. CLICKS SHOULD NOT EXCEED IMPRESSIONS
# ==========================================

check_rule(
    "Clicks <= Impressions",
    (ad_performance["clicks"] > ad_performance["impressions"]).sum()
)

# ==========================================
# 2. ADVERTISING SPEND SHOULD NOT BE NEGATIVE
# ==========================================

check_rule(
    "Advertising Spend >= 0",
    (ad_performance["advertising_spend_inr"] < 0).sum()
)

# ==========================================
# 3. CAMPAIGN BUDGET SHOULD NOT BE NEGATIVE
# ==========================================

check_rule(
    "Allocated Budget >= 0",
    (ad_campaigns["allocated_budget_inr"] < 0).sum()
)

# ==========================================
# 4. DISCOUNT SHOULD NOT EXCEED GROSS REVENUE
# ==========================================

check_rule(
    "Discount <= Gross Revenue",
    (orders["discount_amount_inr"] > orders["gross_revenue_inr"]).sum()
)

# ==========================================
# 5. NET REVENUE CALCULATION
# ==========================================

calculated_net_revenue = (
    orders["gross_revenue_inr"]
    - orders["discount_amount_inr"]
)

revenue_difference = (
    orders["net_revenue_inr"] - calculated_net_revenue
).abs()

check_rule(
    "Net Revenue = Gross Revenue - Discount (tolerance 0.01)",
    (revenue_difference > 0.01).sum()
)

# ==========================================
# 6. PRODUCT QUANTITY SHOULD BE POSITIVE
# ==========================================

check_rule(
    "Product Quantity > 0",
    (order_items["quantity"] <= 0).sum()
)

# ==========================================
# 7. PRODUCT SELLING PRICE SHOULD NOT BE NEGATIVE
# ==========================================

check_rule(
    "Selling Price >= 0",
    (order_items["selling_price_inr"] < 0).sum()
)

# ==========================================
# 8. PRODUCT COST SHOULD NOT BE NEGATIVE
# ==========================================

check_rule(
    "Product Cost >= 0",
    (order_items["product_cost_inr"] < 0).sum()
)

# ==========================================
# 9. REFUND AMOUNT SHOULD BE POSITIVE
# ==========================================

check_rule(
    "Refund Amount > 0",
    (refunds["refund_amount_inr"] <= 0).sum()
)

# ==========================================
# 10. CAMPAIGN START DATE <= END DATE
# ==========================================

ad_campaigns["campaign_start_date"] = pd.to_datetime(
    ad_campaigns["campaign_start_date"],
    errors="coerce"
)

ad_campaigns["campaign_end_date"] = pd.to_datetime(
    ad_campaigns["campaign_end_date"],
    errors="coerce"
)

check_rule(
    "Campaign Start Date <= End Date",
    (
        ad_campaigns["campaign_start_date"]
        > ad_campaigns["campaign_end_date"]
    ).sum()
)

# ==========================================
# FINAL VALIDATION SUMMARY
# ==========================================

print("\n" + "=" * 70)
print("BUSINESS RULE VALIDATION SUMMARY")
print("=" * 70)

summary = pd.DataFrame(results)
print(summary.to_string(index=False))

print("\nTotal Rules:", len(summary))
print("Passed Rules:", (summary["Status"] == "PASS").sum())
print("Rules Requiring Investigation:",
      (summary["Status"] == "INVESTIGATE").sum())

print("\nBusiness Rule Validation Completed!")
