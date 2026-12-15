
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. LOAD DATASETS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Dataset"

sessions = pd.read_csv(DATA_DIR / "Website_Sessions.csv")
campaigns = pd.read_csv(DATA_DIR / "Ad_Campaigns.csv")
ad_performance = pd.read_csv(DATA_DIR / "Ad_Performance.csv")
orders = pd.read_csv(DATA_DIR / "Orders.csv")
attribution = pd.read_csv(DATA_DIR / "Campaign_Attribution.csv")

print("=" * 65)
print("GLOWCART - MARKETING FUNNEL ANALYSIS")
print("=" * 65)


# --------------------------------------------------
# 2. IDENTIFY REQUIRED COLUMNS
# --------------------------------------------------

def find_column(df, candidates, dataset_name):
    for column in candidates:
        if column in df.columns:
            return column

    raise ValueError(
        f"Required column not found in {dataset_name}. "
        f"Available columns: {list(df.columns)}"
    )


campaign_id_col = find_column(
    campaigns, ["campaign_id"], "Ad_Campaigns"
)

channel_col = find_column(
    campaigns,
    ["marketing_channel", "channel", "platform"],
    "Ad_Campaigns"
)

session_campaign_col = find_column(
    sessions, ["campaign_id"], "Website_Sessions"
)

session_id_col = find_column(
    sessions, ["session_id"], "Website_Sessions"
)

converted_col = find_column(
    sessions, ["converted"], "Website_Sessions"
)

ad_campaign_col = find_column(
    ad_performance, ["campaign_id"], "Ad_Performance"
)

clicks_col = find_column(
    ad_performance, ["clicks"], "Ad_Performance"
)

order_session_col = find_column(
    orders, ["session_id"], "Orders"
)

order_id_col = find_column(
    orders, ["order_id"], "Orders"
)

order_status_col = find_column(
    orders, ["order_status"], "Orders"
)

attribution_order_col = find_column(
    attribution, ["order_id"], "Campaign_Attribution"
)

attribution_channel_col = find_column(
    attribution, ["attributed_channel"], "Campaign_Attribution"
)


# --------------------------------------------------
# 3. IDENTIFY PAID CAMPAIGNS
# --------------------------------------------------

paid_campaigns = campaigns[
    campaigns[channel_col].astype(str).str.strip().str.lower().isin(
        ["google ads", "meta ads"]
    )
].copy()

paid_campaigns = paid_campaigns[
    [campaign_id_col, channel_col]
].drop_duplicates()

paid_campaigns[channel_col] = (
    paid_campaigns[channel_col].astype(str).str.strip()
)

paid_campaign_ids = set(paid_campaigns[campaign_id_col])

print("\nPaid advertising channels:")
print(paid_campaigns[channel_col].value_counts())


# --------------------------------------------------
# 4. CALCULATE ADVERTISING CLICKS
# --------------------------------------------------

paid_ad_performance = ad_performance[
    ad_performance[ad_campaign_col].isin(paid_campaign_ids)
].copy()

clicks_by_channel = (
    paid_ad_performance
    .merge(
        paid_campaigns,
        left_on=ad_campaign_col,
        right_on=campaign_id_col,
        how="inner"
    )
    .groupby(channel_col)[clicks_col]
    .sum()
    .rename("Advertising_Clicks")
)


# --------------------------------------------------
# 5. CALCULATE PAID WEBSITE SESSIONS
# --------------------------------------------------

paid_sessions = sessions.merge(
    paid_campaigns,
    left_on=session_campaign_col,
    right_on=campaign_id_col,
    how="inner"
)

sessions_by_channel = (
    paid_sessions.groupby(channel_col)[session_id_col]
    .nunique()
    .rename("Paid_Website_Sessions")
)


# --------------------------------------------------
# 6. CALCULATE CONVERTED PAID SESSIONS
# --------------------------------------------------

paid_sessions["_converted_flag"] = (
    paid_sessions[converted_col]
    .astype(str)
    .str.strip()
    .str.lower()
    .isin(["true", "1", "yes"])
)

converted_sessions = paid_sessions[
    paid_sessions["_converted_flag"]
].copy()

converted_by_channel = (
    converted_sessions.groupby(channel_col)[session_id_col]
    .nunique()
    .rename("Sessions_Generating_Orders")
)


# --------------------------------------------------
# 7. CALCULATE DELIVERED PAID-ATTRIBUTED ORDERS
# --------------------------------------------------

paid_channels = ["google ads", "meta ads"]

paid_attribution = attribution[
    attribution[attribution_channel_col]
    .astype(str)
    .str.strip()
    .str.lower()
    .isin(paid_channels)
].copy()

delivered_orders = orders[
    orders[order_status_col]
    .astype(str)
    .str.strip()
    .str.lower()
    .eq("delivered")
].copy()

delivered_paid_attribution = paid_attribution.merge(
    delivered_orders[[order_id_col]],
    left_on=attribution_order_col,
    right_on=order_id_col,
    how="inner"
)

delivered_by_channel = (
    delivered_paid_attribution
    .groupby(attribution_channel_col)[attribution_order_col]
    .nunique()
    .rename("Delivered_Attributed_Orders")
)

delivered_by_channel.index.name = channel_col


# --------------------------------------------------
# 8. COMBINE FUNNEL METRICS
# --------------------------------------------------

funnel = pd.concat(
    [
        clicks_by_channel,
        sessions_by_channel,
        converted_by_channel,
        delivered_by_channel
    ],
    axis=1
).fillna(0)

funnel = funnel.reset_index()

count_columns = [
    "Advertising_Clicks",
    "Paid_Website_Sessions",
    "Sessions_Generating_Orders",
    "Delivered_Attributed_Orders"
]

for column in count_columns:
    funnel[column] = funnel[column].astype(int)

funnel["Session_to_Order_Rate_Percent"] = (
    funnel["Sessions_Generating_Orders"]
    / funnel["Paid_Website_Sessions"].replace(0, pd.NA)
) * 100

funnel["Delivered_Orders_per_Paid_Session_Percent"] = (
    funnel["Delivered_Attributed_Orders"]
    / funnel["Paid_Website_Sessions"].replace(0, pd.NA)
) * 100


# --------------------------------------------------
# 9. OVERALL FUNNEL
# --------------------------------------------------

overall = pd.DataFrame({
    "Metric": [
        "Advertising Clicks",
        "Paid Website Sessions",
        "Sessions Generating Orders",
        "Delivered Attributed Orders"
    ],
    "Value": [
        paid_ad_performance[clicks_col].sum(),
        paid_sessions[session_id_col].nunique(),
        converted_sessions[session_id_col].nunique(),
        delivered_paid_attribution[attribution_order_col].nunique()
    ]
})


# --------------------------------------------------
# 10. DISPLAY RESULTS
# --------------------------------------------------

print("\n" + "=" * 65)
print("CHANNEL-WISE MARKETING FUNNEL")
print("=" * 65)

print(funnel.round(2).to_string(index=False))

print("\n" + "=" * 65)
print("OVERALL MARKETING FUNNEL")
print("=" * 65)

print(overall.to_string(index=False))


# --------------------------------------------------
# 11. EXPORT RESULTS
# --------------------------------------------------

funnel.to_csv(
    BASE_DIR / "GlowCart_Marketing_Funnel.csv",
    index=False
)

overall.to_csv(
    BASE_DIR / "GlowCart_Overall_Funnel.csv",
    index=False
)

print("\nAnalysis completed successfully!")
print("Files created:")
print("1. GlowCart_Marketing_Funnel.csv")
print("2. GlowCart_Overall_Funnel.csv")
