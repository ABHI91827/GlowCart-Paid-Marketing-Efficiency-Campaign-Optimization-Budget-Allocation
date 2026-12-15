
import pandas as pd
import numpy as np
from pathlib import Path
from scipy.stats import norm, ttest_ind

# ==========================================================
# GLOWCART - CORRECTED CUSTOMER EXPERIMENT ANALYSIS
# Intention-to-Treat (ITT)
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "Dataset"

# ----------------------------------------------------------
# 1. LOAD DATASETS
# ----------------------------------------------------------

experiment = pd.read_csv(
    DATA_DIR / "Experiment_Assignments.csv"
)

orders = pd.read_csv(
    DATA_DIR / "Orders.csv"
)

print("=" * 75)
print("GLOWCART - CORRECTED CUSTOMER EXPERIMENT ANALYSIS")
print("=" * 75)


# ----------------------------------------------------------
# 2. VALIDATE REQUIRED COLUMNS
# ----------------------------------------------------------

experiment_required = [
    "experiment_id",
    "customer_id",
    "assignment_group",
    "assignment_date",
    "experiment_start_date",
    "experiment_end_date",
    "observed_paid_exposure_after_assignment",
    "holdout_exposure_leakage_flag"
]

orders_required = [
    "order_id",
    "customer_id",
    "order_date",
    "order_status",
    "net_revenue_inr"
]

for col in experiment_required:
    if col not in experiment.columns:
        raise ValueError(
            f"Missing experiment column: {col}"
        )

for col in orders_required:
    if col not in orders.columns:
        raise ValueError(
            f"Missing order column: {col}"
        )


# ----------------------------------------------------------
# 3. CHECK CUSTOMER ASSIGNMENTS
# ----------------------------------------------------------

print("\n1. EXPERIMENT DATA VALIDATION")
print("-" * 75)

print("Total experiment records:", len(experiment))
print(
    "Unique experiment customers:",
    experiment["customer_id"].nunique()
)

if experiment["customer_id"].isna().any():
    raise ValueError("Missing customer IDs in experiment data.")

if experiment["customer_id"].duplicated().any():
    raise ValueError("Duplicate customer assignments found.")

experiment["assignment_group"] = (
    experiment["assignment_group"]
    .astype(str)
    .str.strip()
    .str.title()
)

valid_groups = ["Treatment", "Holdout"]

if not experiment["assignment_group"].isin(valid_groups).all():
    raise ValueError("Unexpected experiment group found.")

# Convert dates
date_columns = [
    "assignment_date",
    "experiment_start_date",
    "experiment_end_date"
]

for col in date_columns:
    experiment[col] = pd.to_datetime(
        experiment[col],
        errors="coerce"
    )

if experiment[date_columns].isna().any().any():
    raise ValueError("Invalid or missing experiment dates.")

if (
    experiment["assignment_date"]
    < experiment["experiment_start_date"]
).any():
    raise ValueError(
        "Some customers were assigned before experiment start."
    )

if (
    experiment["assignment_date"]
    > experiment["experiment_end_date"]
).any():
    raise ValueError(
        "Some customers were assigned after experiment end."
    )

print("\nAssignment group distribution:")
print(experiment["assignment_group"].value_counts())


# ----------------------------------------------------------
# 4. PREPARE ORDER DATA
# ----------------------------------------------------------

print("\n2. ORDER DATA VALIDATION")
print("-" * 75)

print("Total orders:", len(orders))
print("Unique order IDs:", orders["order_id"].nunique())

if orders["order_id"].duplicated().any():
    raise ValueError("Duplicate order IDs found.")

orders["order_date"] = pd.to_datetime(
    orders["order_date"],
    errors="coerce"
)

orders["net_revenue_inr"] = pd.to_numeric(
    orders["net_revenue_inr"],
    errors="coerce"
)

if orders["order_date"].isna().any():
    raise ValueError("Invalid order dates found.")

if orders["net_revenue_inr"].isna().any():
    raise ValueError("Invalid order revenue found.")

orders["_status"] = (
    orders["order_status"]
    .astype(str)
    .str.strip()
    .str.lower()
)

print("\nOrder status distribution:")
print(orders["_status"].value_counts())


# ----------------------------------------------------------
# 5. MATCH ORDERS WITH EXPERIMENT CUSTOMERS
# ----------------------------------------------------------

print("\n3. MATCHING ORDERS WITH ASSIGNED CUSTOMERS")
print("-" * 75)

matched_orders = orders.merge(
    experiment[
        [
            "experiment_id",
            "customer_id",
            "assignment_group",
            "assignment_date",
            "experiment_start_date",
            "experiment_end_date"
        ]
    ],
    on="customer_id",
    how="inner",
    validate="many_to_one"
)

print(
    "Orders belonging to experiment customers:",
    len(matched_orders)
)

# Orders before assignment are not experiment outcomes
pre_assignment_orders = matched_orders[
    matched_orders["order_date"]
    < matched_orders["assignment_date"]
].copy()

# Orders within the post-assignment experiment period
post_assignment_orders = matched_orders[
    (
        matched_orders["order_date"]
        >= matched_orders["assignment_date"]
    )
    &
    (
        matched_orders["order_date"]
        <= matched_orders["experiment_end_date"]
    )
].copy()

print(
    "Orders before customer assignment:",
    len(pre_assignment_orders)
)

print(
    "Orders after assignment within experiment period:",
    len(post_assignment_orders)
)

print(
    "Post-assignment order status distribution:"
)

print(
    post_assignment_orders["_status"].value_counts()
)


# ----------------------------------------------------------
# 6. CALCULATE DELIVERED CUSTOMER OUTCOMES
# ----------------------------------------------------------

print("\n4. CALCULATING POST-ASSIGNMENT OUTCOMES")
print("-" * 75)

delivered_orders = post_assignment_orders[
    post_assignment_orders["_status"] == "delivered"
].copy()

customer_outcomes = delivered_orders.groupby(
    "customer_id"
).agg(
    Delivered_Orders=("order_id", "nunique"),
    Delivered_Revenue=("net_revenue_inr", "sum")
).reset_index()

# One row per assigned customer, including non-purchasers
analysis = experiment.merge(
    customer_outcomes,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

analysis["Delivered_Orders"] = (
    analysis["Delivered_Orders"].fillna(0)
)

analysis["Delivered_Revenue"] = (
    analysis["Delivered_Revenue"].fillna(0)
)

analysis["Purchased"] = (
    analysis["Delivered_Orders"] > 0
).astype(int)


# ----------------------------------------------------------
# 7. TREATMENT VS HOLDOUT SUMMARY
# ----------------------------------------------------------

print("\n5. TREATMENT VS HOLDOUT PERFORMANCE")
print("-" * 75)

summary = analysis.groupby(
    "assignment_group"
).agg(
    Assigned_Customers=("customer_id", "nunique"),
    Delivered_Customers=("Purchased", "sum"),
    Delivered_Orders=("Delivered_Orders", "sum"),
    Delivered_Revenue=("Delivered_Revenue", "sum")
).reset_index()

summary["Delivered_Customer_Rate_Percent"] = (
    summary["Delivered_Customers"]
    / summary["Assigned_Customers"]
) * 100

summary["Revenue_Per_Assigned_Customer"] = (
    summary["Delivered_Revenue"]
    / summary["Assigned_Customers"]
)

summary["Average_Revenue_Per_Delivered_Customer"] = (
    summary["Delivered_Revenue"]
    / summary["Delivered_Customers"].replace(0, np.nan)
)

summary["Orders_Per_Assigned_Customer"] = (
    summary["Delivered_Orders"]
    / summary["Assigned_Customers"]
)

print(summary.round(2).to_string(index=False))


# ----------------------------------------------------------
# 8. EXPOSURE AND HOLDOUT LEAKAGE VALIDATION
# ----------------------------------------------------------

print("\n6. RETARGETING EXPOSURE VALIDATION")
print("-" * 75)

def to_bool(series):
    return (
        series.astype(str)
        .str.strip()
        .str.lower()
        .isin(["true", "1", "yes"])
    )

analysis["_exposed"] = to_bool(
    analysis["observed_paid_exposure_after_assignment"]
)

analysis["_leakage"] = to_bool(
    analysis["holdout_exposure_leakage_flag"]
)

exposure_summary = analysis.groupby(
    "assignment_group"
).agg(
    Assigned_Customers=("customer_id", "nunique"),
    Exposed_Customers=("_exposed", "sum"),
    Holdout_Leakage_Customers=("_leakage", "sum")
).reset_index()

exposure_summary["Exposure_Rate_Percent"] = (
    exposure_summary["Exposed_Customers"]
    / exposure_summary["Assigned_Customers"]
) * 100

print(exposure_summary.round(2).to_string(index=False))

print(
    "\nHoldout customers with exposure leakage:",
    int(
        analysis.loc[
            analysis["assignment_group"] == "Holdout",
            "_leakage"
        ].sum()
    )
)


# ----------------------------------------------------------
# 9. TWO-PROPORTION Z-TEST
# Delivered customer rate
# ----------------------------------------------------------

print("\n7. STATISTICAL TEST - DELIVERED CUSTOMER RATE")
print("-" * 75)

treatment = analysis[
    analysis["assignment_group"] == "Treatment"
].copy()

holdout = analysis[
    analysis["assignment_group"] == "Holdout"
].copy()

t_success = int(treatment["Purchased"].sum())
t_total = len(treatment)

h_success = int(holdout["Purchased"].sum())
h_total = len(holdout)

t_rate = t_success / t_total
h_rate = h_success / h_total

pooled_rate = (
    t_success + h_success
) / (
    t_total + h_total
)

standard_error = np.sqrt(
    pooled_rate * (1 - pooled_rate)
    * (1 / t_total + 1 / h_total)
)

z_statistic = (
    t_rate - h_rate
) / standard_error

conversion_p_value = 2 * (
    norm.sf(abs(z_statistic))
)

print(f"Treatment rate: {t_rate * 100:.2f}%")
print(f"Holdout rate: {h_rate * 100:.2f}%")

print(
    "Difference in percentage points:",
    round((t_rate - h_rate) * 100, 2)
)

print(f"Z-statistic: {z_statistic:.4f}")
print(f"P-value: {conversion_p_value:.4f}")

if conversion_p_value < 0.05:
    print("Result: Statistically significant difference.")
else:
    print("Result: No statistically significant difference.")


# ----------------------------------------------------------
# 10. WELCH'S T-TEST
# Revenue per assigned customer
# ----------------------------------------------------------

print("\n8. STATISTICAL TEST - REVENUE PER ASSIGNED CUSTOMER")
print("-" * 75)

revenue_test = ttest_ind(
    treatment["Delivered_Revenue"],
    holdout["Delivered_Revenue"],
    equal_var=False
)

t_revenue = treatment["Delivered_Revenue"].mean()
h_revenue = holdout["Delivered_Revenue"].mean()

print(f"Treatment revenue per customer: Rs. {t_revenue:,.2f}")
print(f"Holdout revenue per customer: Rs. {h_revenue:,.2f}")

print(
    f"Revenue difference: Rs. {t_revenue - h_revenue:,.2f}"
)

print(f"T-statistic: {revenue_test.statistic:.4f}")
print(f"P-value: {revenue_test.pvalue:.4f}")

if revenue_test.pvalue < 0.05:
    print("Result: Statistically significant revenue difference.")
else:
    print("Result: No statistically significant revenue difference.")


# ----------------------------------------------------------
# 11. FINAL BUSINESS INTERPRETATION
# ----------------------------------------------------------

print("\n9. FINAL BUSINESS INTERPRETATION")
print("-" * 75)

if conversion_p_value < 0.05:
    print(
        "There is a statistically significant difference "
        "in delivered customer rates."
    )
else:
    print(
        "There is insufficient evidence of a difference "
        "in delivered customer rates."
    )

if revenue_test.pvalue < 0.05:
    print(
        "There is a statistically significant difference "
        "in delivered revenue per assigned customer."
    )
else:
    print(
        "There is insufficient evidence of a difference "
        "in delivered revenue per assigned customer."
    )

print("\nIMPORTANT LIMITATIONS:")
print("1. Results use post-assignment delivered orders.")
print("2. Primary comparison follows original group assignment (ITT).")
print("3. Exposure is analysed separately, not used to reassign customers.")
print("4. Check randomization and holdout leakage before causal claims.")
print("5. Retargeting cost is required to calculate incremental profit.")


# ----------------------------------------------------------
# 12. EXPORT RESULTS
# ----------------------------------------------------------

summary.to_csv(
    BASE_DIR / "GlowCart_Corrected_Experiment_Summary.csv",
    index=False
)

analysis.to_csv(
    BASE_DIR / "GlowCart_Corrected_Experiment_Customer_Results.csv",
    index=False
)

exposure_summary.to_csv(
    BASE_DIR / "GlowCart_Experiment_Exposure_Summary.csv",
    index=False
)

print("\n" + "=" * 75)
print("CORRECTED EXPERIMENT ANALYSIS COMPLETED")
print("=" * 75)

print("Files generated:")
print("1. GlowCart_Corrected_Experiment_Summary.csv")
print("2. GlowCart_Corrected_Experiment_Customer_Results.csv")
print("3. GlowCart_Experiment_Exposure_Summary.csv")
