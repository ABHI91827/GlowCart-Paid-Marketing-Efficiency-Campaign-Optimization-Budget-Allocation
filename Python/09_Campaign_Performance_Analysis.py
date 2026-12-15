
import pandas as pd
from pathlib import Path

# ==========================================
# 1. LOAD DATASETS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Dataset"

ad_performance = pd.read_csv(DATA_DIR / "Ad_Performance.csv")
campaigns = pd.read_csv(DATA_DIR / "Ad_Campaigns.csv")
attribution = pd.read_csv(DATA_DIR / "Campaign_Attribution.csv")
orders = pd.read_csv(DATA_DIR / "Orders.csv")
customers = pd.read_csv(DATA_DIR / "Customers.csv")

# ==========================================
# 2. CAMPAIGN-LEVEL AD PERFORMANCE
# ==========================================

ad_data = ad_performance.merge(
    campaigns,
    on="campaign_id",
    how="left"
)

campaign_metrics = (
    ad_data.groupby(
        ["campaign_id", "campaign_name", "marketing_channel"],
        as_index=False
    )
    .agg(
        impressions=("impressions", "sum"),
        clicks=("clicks", "sum"),
        advertising_spend_inr=("advertising_spend_inr", "sum"),
        platform_conversions=(
            "platform_reported_conversions", "sum"
        ),
        platform_revenue_inr=(
            "platform_reported_revenue_inr", "sum"
        )
    )
)

# ==========================================
# 3. ADD CAMPAIGN BUDGET
# ==========================================

campaign_metrics = campaign_metrics.merge(
    campaigns[["campaign_id", "allocated_budget_inr"]],
    on="campaign_id",
    how="left"
)

# ==========================================
# 4. DELIVERED ATTRIBUTED REVENUE
# ==========================================

delivered_orders = orders[
    orders["order_status"].str.lower() == "delivered"
]

delivered_attribution = attribution[
    attribution["order_id"].isin(
        delivered_orders["order_id"]
    )
]

attributed_metrics = (
    delivered_attribution.groupby("campaign_id")
    .agg(
        delivered_orders=("order_id", "nunique"),
        attributed_revenue_inr=(
            "attributed_revenue_inr", "sum"
        )
    )
    .reset_index()
)

campaign_metrics = campaign_metrics.merge(
    attributed_metrics,
    on="campaign_id",
    how="left"
)

# ==========================================
# 5. NEW CUSTOMER ACQUISITION
# ==========================================

new_customers = (
    customers.dropna(subset=["acquisition_campaign_id"])
    .groupby("acquisition_campaign_id")
    .agg(
        new_customers=("customer_id", "nunique")
    )
    .reset_index()
    .rename(
        columns={
            "acquisition_campaign_id": "campaign_id"
        }
    )
)

campaign_metrics = campaign_metrics.merge(
    new_customers,
    on="campaign_id",
    how="left"
)

# ==========================================
# 6. CALCULATE CAMPAIGN KPIs
# ==========================================

for column in [
    "delivered_orders",
    "attributed_revenue_inr",
    "new_customers"
]:
    campaign_metrics[column] = (
        campaign_metrics[column].fillna(0)
    )

campaign_metrics["CTR_pct"] = (
    campaign_metrics["clicks"] /
    campaign_metrics["impressions"] * 100
)

campaign_metrics["CPC_inr"] = (
    campaign_metrics["advertising_spend_inr"] /
    campaign_metrics["clicks"]
)

campaign_metrics["Conversion_Rate_pct"] = (
    campaign_metrics["platform_conversions"] /
    campaign_metrics["clicks"] * 100
)

campaign_metrics["ROAS"] = (
    campaign_metrics["attributed_revenue_inr"] /
    campaign_metrics["advertising_spend_inr"]
)

campaign_metrics["CAC_inr"] = (
    campaign_metrics["advertising_spend_inr"] /
    campaign_metrics["new_customers"].replace(0, pd.NA)
)

campaign_metrics["Budget_Utilization_pct"] = (
    campaign_metrics["advertising_spend_inr"] /
    campaign_metrics["allocated_budget_inr"] * 100
)

# ==========================================
# 7. CLASSIFY CAMPAIGN PERFORMANCE
# ==========================================

campaign_metrics["Performance_Category"] = (
    campaign_metrics["ROAS"].apply(
        lambda x: "ROAS >= 1" if x >= 1
        else "ROAS < 1"
    )
)

# ==========================================
# 8. TOP AND BOTTOM CAMPAIGNS
# ==========================================

campaign_metrics = campaign_metrics.sort_values(
    "ROAS",
    ascending=False
)

display_columns = [
    "campaign_id",
    "marketing_channel",
    "advertising_spend_inr",
    "attributed_revenue_inr",
    "ROAS",
    "CAC_inr",
    "CTR_pct",
    "CPC_inr",
    "Budget_Utilization_pct",
    "Performance_Category"
]

print("\n========== TOP 10 CAMPAIGNS ==========")

print(
    campaign_metrics[display_columns]
    .head(10)
    .to_string(index=False)
)

print("\n========== BOTTOM 10 CAMPAIGNS ==========")

print(
    campaign_metrics[display_columns]
    .tail(10)
    .sort_values("ROAS")
    .to_string(index=False)
)

# ==========================================
# 9. CHANNEL-WISE CAMPAIGN SUMMARY
# ==========================================

print("\n========== CAMPAIGN SUMMARY ==========")

print(
    campaign_metrics.groupby("marketing_channel")
    .agg(
        total_campaigns=("campaign_id", "nunique"),
        total_spend=("advertising_spend_inr", "sum"),
        total_revenue=("attributed_revenue_inr", "sum"),
        total_new_customers=("new_customers", "sum")
    )
)

# ==========================================
# 10. EXPORT RESULTS
# ==========================================

output_path = (
    BASE_DIR / "GlowCart_Campaign_Performance.csv"
)

campaign_metrics.to_csv(output_path, index=False)

print("\nCampaign analysis saved:")
print(output_path)
