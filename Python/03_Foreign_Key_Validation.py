
import pandas as pd
from pathlib import Path

# ==========================================
# TASK 6: FOREIGN KEY VALIDATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Dataset"

# Load required datasets
customers = pd.read_csv(DATA_DIR / "Customers.csv")
orders = pd.read_csv(DATA_DIR / "Orders.csv")
website_sessions = pd.read_csv(DATA_DIR / "Website_Sessions.csv")
order_items = pd.read_csv(DATA_DIR / "Order_Items.csv")
refunds = pd.read_csv(DATA_DIR / "Refunds.csv")
campaign_attribution = pd.read_csv(
    DATA_DIR / "Campaign_Attribution.csv"
)
ad_campaigns = pd.read_csv(DATA_DIR / "Ad_Campaigns.csv")
ad_performance = pd.read_csv(DATA_DIR / "Ad_Performance.csv")

# ==========================================
# DEFINE FOREIGN KEY RELATIONSHIPS
# ==========================================

foreign_key_checks = [
    (
        "Orders",
        orders,
        "customer_id",
        "Customers",
        customers,
        "customer_id"
    ),
    (
        "Orders",
        orders,
        "session_id",
        "Website_Sessions",
        website_sessions,
        "session_id"
    ),
    (
        "Order_Items",
        order_items,
        "order_id",
        "Orders",
        orders,
        "order_id"
    ),
    (
        "Refunds",
        refunds,
        "order_id",
        "Orders",
        orders,
        "order_id"
    ),
    (
        "Campaign_Attribution",
        campaign_attribution,
        "order_id",
        "Orders",
        orders,
        "order_id"
    ),
    (
        "Campaign_Attribution",
        campaign_attribution,
        "customer_id",
        "Customers",
        customers,
        "customer_id"
    ),
    (
        "Campaign_Attribution",
        campaign_attribution,
        "session_id",
        "Website_Sessions",
        website_sessions,
        "session_id"
    ),
    (
        "Ad_Performance",
        ad_performance,
        "campaign_id",
        "Ad_Campaigns",
        ad_campaigns,
        "campaign_id"
    ),
    (
        "Website_Sessions",
        website_sessions,
        "campaign_id",
        "Ad_Campaigns",
        ad_campaigns,
        "campaign_id"
    ),
    (
        "Customers",
        customers,
        "acquisition_campaign_id",
        "Ad_Campaigns",
        ad_campaigns,
        "campaign_id"
    )
]

# ==========================================
# VALIDATE FOREIGN KEYS
# ==========================================

print("=" * 70)
print("FOREIGN KEY & REFERENTIAL INTEGRITY VALIDATION")
print("=" * 70)

for (
    child_name,
    child_df,
    child_column,
    parent_name,
    parent_df,
    parent_column
) in foreign_key_checks:

    # Ignore missing foreign keys during orphan check
    valid_values = child_df[child_column].dropna()

    # Identify references that do not exist in parent dataset
    orphan_values = valid_values[
        ~valid_values.isin(parent_df[parent_column])
    ]

    orphan_count = orphan_values.nunique()

    missing_count = child_df[child_column].isnull().sum()

    print("\n" + "-" * 70)
    print(f"Child Dataset: {child_name}")
    print(f"Foreign Key: {child_column}")
    print(f"Parent Dataset: {parent_name}")
    print(f"Parent Key: {parent_column}")
    print(f"Total Records: {len(child_df)}")
    print(f"Missing Foreign Keys: {missing_count}")
    print(f"Orphan Records: {len(orphan_values)}")
    print(f"Distinct Orphan Values: {orphan_count}")

    if len(orphan_values) == 0:
        print("Status: PASS")
    else:
        print("Status: INVESTIGATION REQUIRED")

print("\nForeign Key Validation Completed!")
