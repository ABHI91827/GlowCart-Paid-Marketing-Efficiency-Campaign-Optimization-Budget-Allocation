
import pandas as pd
from pathlib import Path

# ==========================================
# TASK 7: DATA TYPE & DATE VALIDATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Dataset"

# Load datasets
ad_campaigns = pd.read_csv(DATA_DIR / "Ad_Campaigns.csv")
ad_performance = pd.read_csv(DATA_DIR / "Ad_Performance.csv")
campaign_attribution = pd.read_csv(
    DATA_DIR / "Campaign_Attribution.csv"
)
customers = pd.read_csv(DATA_DIR / "Customers.csv")
experiment_assignments = pd.read_csv(
    DATA_DIR / "Experiment_Assignments.csv"
)
orders = pd.read_csv(DATA_DIR / "Orders.csv")
refunds = pd.read_csv(DATA_DIR / "Refunds.csv")
website_sessions = pd.read_csv(
    DATA_DIR / "Website_Sessions.csv"
)

# ==========================================
# DEFINE DATE COLUMNS
# ==========================================

date_columns = {
    "Ad_Campaigns": (
        ad_campaigns,
        ["campaign_start_date", "campaign_end_date"]
    ),
    "Ad_Performance": (
        ad_performance,
        ["report_date"]
    ),
    "Campaign_Attribution": (
        campaign_attribution,
        ["order_date"]
    ),
    "Customers": (
        customers,
        ["first_acquisition_date"]
    ),
    "Experiment_Assignments": (
        experiment_assignments,
        [
            "assignment_date",
            "eligibility_session_date",
            "experiment_start_date",
            "experiment_end_date"
        ]
    ),
    "Orders": (
        orders,
        ["order_date"]
    ),
    "Refunds": (
        refunds,
        ["refund_date"]
    ),
    "Website_Sessions": (
        website_sessions,
        ["session_date"]
    )
}

# ==========================================
# CONVERT AND VALIDATE DATES
# ==========================================

print("=" * 70)
print("DATE TYPE VALIDATION")
print("=" * 70)

for table_name, (df, columns) in date_columns.items():

    print("\nDataset:", table_name)

    for column in columns:

        original_missing = df[column].isnull().sum()

        converted_dates = pd.to_datetime(
            df[column],
            format="%Y-%m-%d",
            errors="coerce"
        )

        invalid_dates = (
            converted_dates.isnull() & df[column].notnull()
        ).sum()

        df[column] = converted_dates

        print("\nColumn:", column)
        print("Data Type:", df[column].dtype)
        print("Original Missing Values:", original_missing)
        print("Invalid Date Values:", invalid_dates)
        print("Missing After Conversion:", df[column].isnull().sum())

# ==========================================
# CAMPAIGN DATE LOGIC
# ==========================================

print("\n" + "=" * 70)
print("CAMPAIGN DATE LOGIC VALIDATION")
print("=" * 70)

invalid_campaign_dates = (
    ad_campaigns["campaign_start_date"]
    > ad_campaigns["campaign_end_date"]
).sum()

print("Campaigns Starting After End Date:",
      invalid_campaign_dates)

# ==========================================
# REPORTING PERIOD VALIDATION
# ==========================================

print("\n" + "=" * 70)
print("REPORTING PERIOD VALIDATION")
print("=" * 70)

print(
    "Minimum Order Date:",
    orders["order_date"].min()
)

print(
    "Maximum Order Date:",
    orders["order_date"].max()
)

print(
    "Minimum Ad Report Date:",
    ad_performance["report_date"].min()
)

print(
    "Maximum Ad Report Date:",
    ad_performance["report_date"].max()
)

print("\nData Type & Date Validation Completed!")
