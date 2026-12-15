
import pandas as pd
from pathlib import Path

# ==========================================
# 1. LOAD DATASETS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Dataset"

ad_performance = pd.read_csv(
    DATA_DIR / "Ad_Performance.csv"
)

campaigns = pd.read_csv(
    DATA_DIR / "Ad_Campaigns.csv"
)

attribution = pd.read_csv(
    DATA_DIR / "Campaign_Attribution.csv"
)

orders = pd.read_csv(
    DATA_DIR / "Orders.csv"
)

# ==========================================
# 2. MERGE CAMPAIGN INFORMATION
# ==========================================

ad_data = ad_performance.merge(
    campaigns[["campaign_id", "marketing_channel"]],
    on="campaign_id",
    how="left"
)

# ==========================================
# 3. CHANNEL-LEVEL AD PERFORMANCE
# ==========================================

channel_performance = (
    ad_data.groupby("marketing_channel")
    .agg(
        impressions=("impressions", "sum"),
        clicks=("clicks", "sum"),
        advertising_spend_inr=(
            "advertising_spend_inr", "sum"
        ),
        platform_conversions=(
            "platform_reported_conversions", "sum"
        ),
        platform_revenue_inr=(
            "platform_reported_revenue_inr", "sum"
        )
    )
    .reset_index()
)

# ==========================================
# 4. CALCULATE MARKETING KPIs
# ==========================================

channel_performance["CTR_pct"] = (
    channel_performance["clicks"] /
    channel_performance["impressions"] * 100
)

channel_performance["CPC_inr"] = (
    channel_performance["advertising_spend_inr"] /
    channel_performance["clicks"]
)

channel_performance["Platform_Conversion_Rate_pct"] = (
    channel_performance["platform_conversions"] /
    channel_performance["clicks"] * 100
)

channel_performance["ROAS"] = (
    channel_performance["platform_revenue_inr"] /
    channel_performance["advertising_spend_inr"]
)

# ==========================================
# 5. DISPLAY RESULTS
# ==========================================

print("\n========== CHANNEL PERFORMANCE ==========")

print(
    channel_performance.to_string(
        index=False,
        formatters={
            "CTR_pct": "{:.2f}%".format,
            "CPC_inr": "₹{:.2f}".format,
            "Platform_Conversion_Rate_pct": "{:.2f}%".format,
            "ROAS": "{:.2f}".format,
            "advertising_spend_inr": "₹{:,.2f}".format,
            "platform_revenue_inr": "₹{:,.2f}".format
        }
    )
)

# ==========================================
# 6. ATTRIBUTED DELIVERED REVENUE
# ==========================================

delivered_orders = orders[
    orders["order_status"].str.lower() == "delivered"
]

delivered_attribution = attribution[
    attribution["order_id"].isin(
        delivered_orders["order_id"]
    )
]

attributed_channel_performance = (
    delivered_attribution.groupby("attributed_channel")
    .agg(
        delivered_attributed_orders=("order_id", "nunique"),
        delivered_attributed_revenue_inr=(
            "attributed_revenue_inr", "sum"
        )
    )
    .reset_index()
)

print("\n========== DELIVERED ATTRIBUTION ==========")

print(
    attributed_channel_performance.to_string(
        index=False,
        formatters={
            "delivered_attributed_revenue_inr":
                "₹{:,.2f}".format
        }
    )
)

# ==========================================
# 7. SAVE OUTPUTS
# ==========================================

output_path = (
    BASE_DIR / "GlowCart_Channel_Performance.csv"
)

channel_performance.to_csv(
    output_path,
    index=False
)

attribution_output_path = (
    BASE_DIR / "GlowCart_Delivered_Attribution.csv"
)

attributed_channel_performance.to_csv(
    attribution_output_path,
    index=False
)

print("\nAnalysis files saved successfully:")
print(output_path)
print(attribution_output_path)
