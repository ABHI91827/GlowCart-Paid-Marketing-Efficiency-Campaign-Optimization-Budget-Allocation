
import pandas as pd
from pathlib import Path

# =====================================================
# 1. LOAD DATASETS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Dataset"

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

data = {
    name: pd.read_csv(DATA_DIR / filename)
    for name, filename in files.items()
}

report = []


def add_result(category, check, status, failed_records, details):
    report.append({
        "Category": category,
        "Validation_Check": check,
        "Status": status,
        "Failed_Records": failed_records,
        "Details": details
    })


# =====================================================
# 2. DATASET STRUCTURE VALIDATION
# =====================================================

print("\n========== DATASET SUMMARY ==========")

for name, df in data.items():

    duplicates = int(df.duplicated().sum())
    missing = int(df.isna().sum().sum())

    print(
        f"{name}: Rows={len(df):,}, "
        f"Columns={len(df.columns)}, "
        f"Duplicates={duplicates:,}, "
        f"Missing_Cells={missing:,}"
    )

    add_result(
        "Dataset Structure",
        f"{name} duplicate check",
        "PASS" if duplicates == 0 else "FAIL",
        duplicates,
        f"Rows={len(df)}, Columns={len(df.columns)}, "
        f"Missing cells={missing}"
    )


# =====================================================
# 3. PRIMARY KEY VALIDATION
# =====================================================

print("\n========== PRIMARY KEY VALIDATION ==========")

primary_keys = {
    "Ad_Campaigns": "campaign_id",
    "Customers": "customer_id",
    "Orders": "order_id",
    "Website_Sessions": "session_id",
    "Refunds": "refund_id"
}

for table, column in primary_keys.items():

    df = data[table]

    duplicate_count = int(df[column].duplicated().sum())
    missing_count = int(df[column].isna().sum())

    failed = duplicate_count + missing_count

    add_result(
        "Primary Key",
        f"{table}.{column}",
        "PASS" if failed == 0 else "FAIL",
        failed,
        f"Duplicate keys={duplicate_count}, "
        f"Missing keys={missing_count}"
    )

    print(
        f"{table}.{column}: "
        f"Duplicates={duplicate_count}, Missing={missing_count}"
    )


# =====================================================
# 4. FOREIGN KEY VALIDATION
# =====================================================

print("\n========== FOREIGN KEY VALIDATION ==========")

foreign_keys = [
    ("Orders", "customer_id", "Customers", "customer_id"),
    ("Orders", "session_id", "Website_Sessions", "session_id"),
    ("Order_Items", "order_id", "Orders", "order_id"),
    ("Refunds", "order_id", "Orders", "order_id"),
    ("Campaign_Attribution", "order_id", "Orders", "order_id"),
    ("Campaign_Attribution", "customer_id", "Customers", "customer_id"),
    ("Campaign_Attribution", "session_id", "Website_Sessions", "session_id"),
    ("Ad_Performance", "campaign_id", "Ad_Campaigns", "campaign_id"),
    ("Website_Sessions", "campaign_id", "Ad_Campaigns", "campaign_id"),
    ("Customers", "acquisition_campaign_id", "Ad_Campaigns", "campaign_id")
]

for child, child_col, parent, parent_col in foreign_keys:

    child_df = data[child]
    parent_df = data[parent]

    valid_values = child_df[child_col].dropna()
    parent_values = parent_df[parent_col].dropna()

    orphan_count = int(
        (~valid_values.isin(parent_values)).sum()
    )

    null_count = int(child_df[child_col].isna().sum())

    add_result(
        "Referential Integrity",
        f"{child}.{child_col} -> {parent}.{parent_col}",
        "PASS" if orphan_count == 0 else "FAIL",
        orphan_count,
        f"Orphan references={orphan_count}, "
        f"Null references={null_count}"
    )

    print(
        f"{child}.{child_col}: "
        f"Orphans={orphan_count}, Nulls={null_count}"
    )


# =====================================================
# 5. DATE VALIDATION
# =====================================================

print("\n========== DATE VALIDATION ==========")

date_columns = {
    "Ad_Campaigns": [
        "campaign_start_date",
        "campaign_end_date"
    ],
    "Ad_Performance": ["report_date"],
    "Campaign_Attribution": ["order_date"],
    "Customers": ["first_acquisition_date"],
    "Experiment_Assignments": [
        "assignment_date",
        "eligibility_session_date",
        "experiment_start_date",
        "experiment_end_date"
    ],
    "Orders": ["order_date"],
    "Refunds": ["refund_date"],
    "Website_Sessions": ["session_date"]
}

for table, columns in date_columns.items():

    for column in columns:

        original = data[table][column]

        converted = pd.to_datetime(
            original,
            errors="coerce"
        )

        invalid_count = int(
            (original.notna() & converted.isna()).sum()
        )

        missing_count = int(original.isna().sum())

        add_result(
            "Date Validation",
            f"{table}.{column}",
            "PASS" if invalid_count == 0 else "FAIL",
            invalid_count,
            f"Invalid dates={invalid_count}, "
            f"Missing dates={missing_count}"
        )

        print(
            f"{table}.{column}: "
            f"Invalid={invalid_count}, Missing={missing_count}"
        )


# =====================================================
# 6. BUSINESS RULE VALIDATION
# =====================================================

print("\n========== BUSINESS RULE VALIDATION ==========")

ap = data["Ad_Performance"]
orders = data["Orders"]
items = data["Order_Items"]
refunds = data["Refunds"]
campaigns = data["Ad_Campaigns"]

rules = []

rules.append((
    "Clicks <= Impressions",
    int((ap["clicks"] > ap["impressions"]).sum())
))

rules.append((
    "Advertising spend >= 0",
    int((ap["advertising_spend_inr"] < 0).sum())
))

rules.append((
    "Allocated budget >= 0",
    int((campaigns["allocated_budget_inr"] < 0).sum())
))

rules.append((
    "Discount <= Gross revenue",
    int((
        orders["discount_amount_inr"] >
        orders["gross_revenue_inr"]
    ).sum())
))

rules.append((
    "Net revenue = Gross revenue - Discount",
    int((
        (
            orders["net_revenue_inr"] -
            (
                orders["gross_revenue_inr"] -
                orders["discount_amount_inr"]
            )
        ).abs() > 0.01
    ).sum())
))

rules.append((
    "Product quantity > 0",
    int((items["quantity"] <= 0).sum())
))

rules.append((
    "Selling price >= 0",
    int((items["selling_price_inr"] < 0).sum())
))

rules.append((
    "Product cost >= 0",
    int((items["product_cost_inr"] < 0).sum())
))

rules.append((
    "Refund amount > 0",
    int((refunds["refund_amount_inr"] <= 0).sum())
))

start_dates = pd.to_datetime(
    campaigns["campaign_start_date"],
    errors="coerce"
)

end_dates = pd.to_datetime(
    campaigns["campaign_end_date"],
    errors="coerce"
)

rules.append((
    "Campaign start date <= end date",
    int((start_dates > end_dates).sum())
))

for rule_name, failed_count in rules:

    add_result(
        "Business Rules",
        rule_name,
        "PASS" if failed_count == 0 else "FAIL",
        failed_count,
        "No violations" if failed_count == 0
        else "Rule violations found"
    )

    print(f"{rule_name}: Failed={failed_count}")


# =====================================================
# 7. FINANCIAL VALIDATION
# =====================================================

print("\n========== FINANCIAL VALIDATION ==========")


# A. AD SPEND VS CAMPAIGN BUDGET

campaign_spend = (
    ap.groupby("campaign_id")["advertising_spend_inr"].sum()
)

budget_check = campaigns.set_index("campaign_id").join(
    campaign_spend.rename("actual_spend")
)

budget_check["actual_spend"] = (
    budget_check["actual_spend"].fillna(0)
)

over_budget = int((
    budget_check["actual_spend"] >
    budget_check["allocated_budget_inr"] + 0.01
).sum())

total_budget = campaigns["allocated_budget_inr"].sum()
total_spend = ap["advertising_spend_inr"].sum()

unspent_budget = total_budget - total_spend

print(f"Total allocated budget: ₹{total_budget:,.2f}")
print(f"Total advertising spend: ₹{total_spend:,.2f}")
print(f"Unspent budget: ₹{unspent_budget:,.2f}")
print(f"Campaigns over budget: {over_budget}")

add_result(
    "Financial Validation",
    "Advertising spend vs allocated budget",
    "PASS" if over_budget == 0 else "FAIL",
    over_budget,
    f"Total budget=₹{total_budget:.2f}, "
    f"Total spend=₹{total_spend:.2f}, "
    f"Unspent=₹{unspent_budget:.2f}"
)


# B. PLATFORM CONVERSION AND REVENUE RECONCILIATION

attribution = data["Campaign_Attribution"].copy()

delivered_orders = orders[
    orders["order_status"].str.lower() == "delivered"
]

delivered_attribution = attribution[
    attribution["order_id"].isin(delivered_orders["order_id"])
]

platform_daily = (
    ap.groupby(["campaign_id", "report_date"], as_index=False)
    .agg(
        reported_conversions=(
            "platform_reported_conversions", "sum"
        ),
        reported_revenue=(
            "platform_reported_revenue_inr", "sum"
        )
    )
)

attribution_daily = (
    delivered_attribution.groupby(
        ["campaign_id", "order_date"], as_index=False
    )
    .agg(
        calculated_conversions=("order_id", "nunique"),
        calculated_revenue=("attributed_revenue_inr", "sum")
    )
)

platform_daily["report_date"] = pd.to_datetime(
    platform_daily["report_date"],
    errors="coerce"
)

attribution_daily["order_date"] = pd.to_datetime(
    attribution_daily["order_date"],
    errors="coerce"
)

reconciliation = platform_daily.merge(
    attribution_daily,
    left_on=["campaign_id", "report_date"],
    right_on=["campaign_id", "order_date"],
    how="outer"
)

for column in [
    "reported_conversions",
    "reported_revenue",
    "calculated_conversions",
    "calculated_revenue"
]:
    reconciliation[column] = (
        reconciliation[column].fillna(0)
    )

conversion_mismatches = int((
    reconciliation["reported_conversions"] !=
    reconciliation["calculated_conversions"]
).sum())

revenue_mismatches = int((
    (
        reconciliation["reported_revenue"] -
        reconciliation["calculated_revenue"]
    ).abs() > 0.01
).sum())

print(
    f"Platform conversion mismatches: "
    f"{conversion_mismatches}"
)

print(
    f"Platform revenue mismatches: "
    f"{revenue_mismatches}"
)

add_result(
    "Financial Validation",
    "Platform conversion reconciliation",
    "PASS" if conversion_mismatches == 0 else "FAIL",
    conversion_mismatches,
    f"Mismatched campaign-date records={conversion_mismatches}"
)

add_result(
    "Financial Validation",
    "Platform revenue reconciliation",
    "PASS" if revenue_mismatches == 0 else "FAIL",
    revenue_mismatches,
    f"Mismatched campaign-date records={revenue_mismatches}"
)


# C. ORDER GROSS REVENUE VS ORDER ITEM REVENUE

item_revenue = (
    items.assign(
        calculated_item_revenue=
        items["quantity"] * items["selling_price_inr"]
    )
    .groupby("order_id")["calculated_item_revenue"]
    .sum()
)

order_check = orders.set_index("order_id").join(
    item_revenue.rename("calculated_item_revenue")
)

item_mismatches = int((
    (
        order_check["gross_revenue_inr"] -
        order_check["calculated_item_revenue"]
    ).abs() > 0.01
).sum())

print(
    f"Order-item revenue mismatches: {item_mismatches}"
)

add_result(
    "Financial Validation",
    "Order gross revenue vs order item revenue",
    "PASS" if item_mismatches == 0 else "FAIL",
    item_mismatches,
    f"Mismatched orders={item_mismatches}"
)


# D. PROCESSED REFUNDS VS ORDER NET REVENUE

processed_refunds = refunds[
    refunds["refund_status"].str.lower() == "processed"
]

refund_totals = (
    processed_refunds.groupby("order_id")[
        "refund_amount_inr"
    ].sum()
)

refund_check = orders.set_index("order_id").join(
    refund_totals.rename("processed_refund_total")
)

refund_check["processed_refund_total"] = (
    refund_check["processed_refund_total"].fillna(0)
)

excess_refunds = int((
    refund_check["processed_refund_total"] >
    refund_check["net_revenue_inr"] + 0.01
).sum())

print(
    f"Orders with excess processed refunds: {excess_refunds}"
)

add_result(
    "Financial Validation",
    "Processed refunds vs order net revenue",
    "PASS" if excess_refunds == 0 else "FAIL",
    excess_refunds,
    f"Orders with excess processed refunds={excess_refunds}"
)


# =====================================================
# 8. FINAL DATA QUALITY REPORT
# =====================================================

report_df = pd.DataFrame(report)

output_path = (
    BASE_DIR / "GlowCart_Final_Data_Quality_Report.csv"
)

report_df.to_csv(output_path, index=False)

print("\n========== FINAL VALIDATION SUMMARY ==========")

print(
    report_df["Status"].value_counts().to_string()
)

print(
    f"\nTotal validation checks: {len(report_df)}"
)

print(
    f"Total failed records: "
    f"{report_df['Failed_Records'].sum()}"
)

print("\nFinal report saved at:")
print(output_path)
