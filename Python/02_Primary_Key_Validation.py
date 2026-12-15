
import pandas as pd
from pathlib import Path

# ==========================================
# TASK 5: PRIMARY KEY VALIDATION
# ==========================================

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Dataset"

# Load only the datasets required for PK validation
ad_campaigns = pd.read_csv(DATA_DIR / "Ad_Campaigns.csv")
customers = pd.read_csv(DATA_DIR / "Customers.csv")
orders = pd.read_csv(DATA_DIR / "Orders.csv")
website_sessions = pd.read_csv(DATA_DIR / "Website_Sessions.csv")
refunds = pd.read_csv(DATA_DIR / "Refunds.csv")

# Define primary keys
primary_keys = {
    "Ad_Campaigns": (ad_campaigns, "campaign_id"),
    "Customers": (customers, "customer_id"),
    "Orders": (orders, "order_id"),
    "Website_Sessions": (website_sessions, "session_id"),
    "Refunds": (refunds, "refund_id")
}

# ==========================================
# VALIDATION
# ==========================================

print("=" * 60)
print("PRIMARY KEY VALIDATION")
print("=" * 60)

for table_name, (df, key_column) in primary_keys.items():

    duplicate_keys = df[key_column].duplicated().sum()
    missing_keys = df[key_column].isnull().sum()
    unique_keys = df[key_column].nunique()

    print("\nDataset:", table_name)
    print("Primary Key:", key_column)
    print("Total Records:", len(df))
    print("Unique Keys:", unique_keys)
    print("Duplicate Keys:", duplicate_keys)
    print("Missing Keys:", missing_keys)

    if duplicate_keys == 0 and missing_keys == 0:
        print("Status: PASS")
    else:
        print("Status: INVESTIGATION REQUIRED")

print("\nPrimary Key Validation Completed!")
