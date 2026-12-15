
import pandas as pd
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Dataset directory
DATA_DIR = BASE_DIR / "Dataset"

# Dataset files
files = {
    "Ad_Campaigns": "Ad_Campaigns.csv",
    "Ad_Performance": "Ad_Performance.csv",
    "Campaign_Attribution": "Campaign_Attribution.csv",
    "Customers": "Customers.csv",
    "Experiment_Assignments": "Experiment_Assignments.csv",
    "Order_Items": "Order_Items.csv",
    "Orders": "Orders.csv",
    "Refunds": "Refunds.csv",
    "Website_Sessions": "Website_Sessions.csv"
}

# Load datasets
data = {}

for table_name, file_name in files.items():

    file_path = DATA_DIR / file_name

    data[table_name] = pd.read_csv(file_path)

    print(f"{table_name}: {data[table_name].shape}")

print("\nAll datasets imported successfully!")

# Total records
total_records = sum(
    df.shape[0] for df in data.values()
)

print("\nTotal records:", total_records)



# ==========================================
# DATASET STRUCTURE INSPECTION
# ==========================================

for table_name, df in data.items():

    print("\n" + "=" * 60)
    print("DATASET:", table_name)
    print("=" * 60)

    print("\nShape:", df.shape)

    print("\nColumn Names:")
    print(df.columns.tolist())

    print("\nData Types:")
    print(df.dtypes)

    print("\nSample Records:")
    print(df.head(3))


# ==========================================
# TASK 3: DUPLICATE AND MISSING VALUE CHECK
# ==========================================

for table_name, df in data.items():

    print("\n" + "=" * 60)
    print("DATA QUALITY CHECK:", table_name)
    print("=" * 60)

    # Total duplicate rows
    print("\nDuplicate Rows:", df.duplicated().sum())

    # Missing values by column
    print("\nMissing Values:")
    print(df.isnull().sum())

    # Total missing values
    print("\nTotal Missing Values:", df.isnull().sum().sum())


   
# ==========================================
# TASK 4: INVESTIGATE MISSING VALUES
# ==========================================

print("\nMISSING CAMPAIGN IDs BY CHANNEL")

print(
    data["Campaign_Attribution"]
    .groupby("attributed_channel")["campaign_id"]
    .apply(lambda x: x.isnull().sum())
)

print("\nMISSING CUSTOMER CAMPAIGN IDs BY CHANNEL")

print(
    data["Customers"]
    .groupby("acquisition_channel")["acquisition_campaign_id"]
    .apply(lambda x: x.isnull().sum())
)

print("\nMISSING ACQUISITION DATES BY CHANNEL")

print(
    data["Customers"]
    .groupby("acquisition_channel")["first_acquisition_date"]
    .apply(lambda x: x.isnull().sum())
)

print("\nMISSING CUSTOMER IDs BY SESSION SOURCE")

print(
    data["Website_Sessions"]
    .groupby("source")["customer_id"]
    .apply(lambda x: x.isnull().sum())
)
