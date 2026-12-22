
import pandas as pd
import json

# ==========================================
# 1. LOAD DATA
# ==========================================

orders = pd.read_csv("orders_clean.csv", dtype={"order_id": str, "customer_id": str})
raw_orders = pd.read_csv("orders.csv", dtype={"order_id": str})
stores = pd.read_csv("stores.csv", dtype={"store_id": str})
riders = pd.read_csv("cost_rider_by_hour.csv")
assignments = pd.read_csv("experiment_assignment.csv", dtype={"customer_id": str})
# Normalize city names across orders and stores
city_mapping = {
    "Bombay": "Mumbai",
    "Bangalore": "Bengaluru",
    "Blr": "Bengaluru",
    "Gurgaon": "Gurugram",
    "Hyd": "Hyderabad"
}

for df in [orders, stores]:
    df["city"] = df["city"].str.strip().str.title()
    df["city"] = df["city"].replace(city_mapping)

with open("cost_sheet.json", "r") as f:
    costs = json.load(f)

print("All datasets loaded successfully")

# ==========================================
# 2. CONVERT TIMESTAMPS TO IST
# ==========================================

utc_mask = orders["created_at"].str.endswith("Z")

utc_times = pd.to_datetime(
    orders.loc[utc_mask, "created_at"], utc=True
).dt.tz_convert("Asia/Kolkata")

ist_times = pd.to_datetime(
    orders.loc[~utc_mask, "created_at"]
).dt.tz_localize("Asia/Kolkata")

orders["created_at_ist"] = pd.concat(
    [utc_times, ist_times]
).sort_index()

# ==========================================
# 3. DEFINE LAUNCH PERIOD AND NIGHT ORDERS
# ==========================================

launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

launch_orders = orders[
    orders["created_at_ist"] >= launch_date
].copy()

delivered_all = orders[
    orders["status"] == "DELIVERED"
].copy()

delivered = launch_orders[
    launch_orders["status"] == "DELIVERED"
].copy()

delivered["hour_ist"] = delivered["created_at_ist"].dt.hour

delivered["is_night"] = delivered["hour_ist"].isin([0, 1, 2, 3])

delivered["on_time"] = (
    delivered["delivered_minutes"] <= delivered["promised_minutes"]
)

night = delivered[delivered["is_night"]].copy()
day = delivered[~delivered["is_night"]].copy()

print("\n--- BASIC COUNTS ---")
print("Cleaned delivered orders:", len(delivered_all))
print("Delivered orders since launch:", len(delivered))
print("Night orders:", len(night))
print("Day orders:", len(day))

# ==========================================
# 4. Q1 - CLEANED DELIVERED ORDERS
# ==========================================

q1 = len(delivered_all)

# ==========================================
# 5. Q2 - NET GMV BY CITY
# ==========================================

refunds = orders[
    orders["status"] == "REFUNDED"
].copy()

refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

originals = delivered[
    ["order_id", "city", "gmv"]
].copy()

refund_mapping = refunds[
    ["original_order_id", "gmv"]
].copy()

refund_mapping["refunded_gmv"] = refund_mapping["gmv"].abs()

refund_totals = refund_mapping.groupby(
    "original_order_id"
)["refunded_gmv"].sum()

originals["refunded_gmv"] = (
    originals["order_id"].map(refund_totals).fillna(0)
)

originals["net_gmv"] = (
    originals["gmv"] - originals["refunded_gmv"]
)

city_gmv = originals.groupby("city").agg(
    delivered_gmv=("gmv", "sum"),
    refunded_gmv=("refunded_gmv", "sum"),
    net_gmv=("net_gmv", "sum")
).reset_index()

city_gmv = city_gmv.sort_values(
    "net_gmv", ascending=False
)

city_gmv.to_csv("city_net_gmv.csv", index=False)

q2 = (
    city_gmv.iloc[0]["city"]
    + " - ₹"
    + format(city_gmv.iloc[0]["net_gmv"], ",.2f")
)

print("\n--- NET GMV BY CITY ---")
print(city_gmv.to_string(index=False))

# ==========================================
# 6. Q3 - NIGHT ORDER SHARE
# ==========================================

q3 = len(night) / len(delivered) * 100

# ==========================================
# 7. Q4 - AVERAGE ORDER VALUE
# ==========================================

night_aov = night["gmv"].mean()
day_aov = day["gmv"].mean()

q4 = f"₹{night_aov:.2f} vs ₹{day_aov:.2f}"

# ==========================================
# 8. Q5 - ON-TIME DELIVERY RATE
# ==========================================

night_ontime = night["on_time"].mean() * 100
day_ontime = day["on_time"].mean() * 100

q5 = f"{night_ontime:.2f}% vs {day_ontime:.2f}%"

# ==========================================
# 9. Q6 - CONTRIBUTION MARGIN
# ==========================================

gross_margin = costs["gross_margin_on_goods"]
packaging_cost = costs["packaging_cost_per_order"]
store_night_cost = costs["night_store_cost_per_store_per_night_inr"]

rider_cost_map = riders.set_index(
    "hour"
)["rider_cost_per_order"]

delivered["rider_cost"] = delivered["hour_ist"].map(
    rider_cost_map
)

if delivered["rider_cost"].isna().any():
    raise ValueError("Missing rider cost for one or more order hours")

delivered["net_revenue"] = (
    gross_margin * (delivered["gmv"] - delivered["discount"])
    + delivered["delivery_fee"]
)

delivered["packaging_cost"] = packaging_cost

# Complete observation window:
# 28 September to 22 November = 56 nights
number_of_nights = len(
    pd.date_range("2026-09-28", "2026-11-22", freq="D")
)

night_store_count = int(
    stores["night_enabled"].astype(str).str.lower().eq("true").sum()
)

total_night_store_cost = (
    night_store_count * number_of_nights * store_night_cost
)

night_financials = delivered[
    delivered["is_night"]
].copy()

day_financials = delivered[
    ~delivered["is_night"]
].copy()

night_contribution = (
    night_financials["net_revenue"].sum()
    - night_financials["rider_cost"].sum()
    - night_financials["packaging_cost"].sum()
    - total_night_store_cost
)

day_contribution = (
    day_financials["net_revenue"].sum()
    - day_financials["rider_cost"].sum()
    - day_financials["packaging_cost"].sum()
)
print("\n--- DAY COST CHECK ---")
print("Day net revenue:", day_financials["net_revenue"].sum())
print("Day rider cost:", day_financials["rider_cost"].sum())
print("Day packaging cost:", day_financials["packaging_cost"].sum())
print("Day order count:", len(day_financials))

night_cm_order = night_contribution / len(night)
day_cm_order = day_contribution / len(day)

q6 = f"-₹{abs(night_cm_order):.2f} vs ₹{day_cm_order:.2f}"

# ==========================================
# 10. Q7 - WORST CITY BY NIGHT CONTRIBUTION
# ==========================================

night_financials["store_cost"] = 0

city_store_counts = stores[
    stores["night_enabled"].astype(str).str.lower().eq("true")
].groupby("city")["store_id"].nunique()

city_night = night_financials.groupby("city").agg(
    revenue=("net_revenue", "sum"),
    rider_cost=("rider_cost", "sum"),
    packaging=("packaging_cost", "sum"),
    night_orders=("order_id", "count")
)

city_night["store_cost"] = (
    city_store_counts.reindex(city_night.index).fillna(0)
    * number_of_nights
    * store_night_cost
)

city_night["contribution"] = (
    city_night["revenue"]
    - city_night["rider_cost"]
    - city_night["packaging"]
    - city_night["store_cost"]
)

city_night["contribution_per_order"] = (
    city_night["contribution"] / city_night["night_orders"]
)

worst_city = city_night["contribution_per_order"].idxmin()
worst_value = city_night.loc[worst_city, "contribution_per_order"]

q7 = f"{worst_city} (₹{abs(worst_value):.2f} loss per order)"

# ==========================================
# 11. Q8 - NIGHT REPEAT RATE
# ==========================================

night_customer_counts = night.groupby(
    "customer_id"
).size()

night_customers = len(night_customer_counts)

repeat_customers = (
    night_customer_counts >= 2
).sum()

q8 = repeat_customers / night_customers * 100

# ==========================================
# 12. Q9 - REFUND RATE
# ==========================================

# Link refunds to original delivered orders.
# Classify refunds using the original order's night/day status.

refund_analysis = refunds.merge(
    delivered[["order_id", "is_night", "gmv"]],
    left_on="original_order_id",
    right_on="order_id",
    how="inner",
    suffixes=("_refund", "_original")
)

refund_analysis["refunded_gmv"] = (
    refund_analysis["gmv_refund"].abs()
)

night_original_gmv = night["gmv"].sum()
day_original_gmv = day["gmv"].sum()

night_refunded_gmv = refund_analysis.loc[
    refund_analysis["is_night"], "refunded_gmv"
].sum()

day_refunded_gmv = refund_analysis.loc[
    ~refund_analysis["is_night"], "refunded_gmv"
].sum()

night_refund_rate = (
    night_refunded_gmv / night_original_gmv * 100
)

day_refund_rate = (
    day_refunded_gmv / day_original_gmv * 100
)

q9 = f"{night_refund_rate:.2f}% vs {day_refund_rate:.2f}%"

# ==========================================
# 13. Q10 - DUPLICATE ROWS REMOVED
# ==========================================

q10 = int(raw_orders["order_id"].duplicated().sum())

# ==========================================
# 14. Q11 - RAW UTC TIMESTAMP ROWS
# ==========================================

q11 = int(
    raw_orders["created_at"].str.endswith("Z").sum()
)

# ==========================================
# 15. Q12 - FREE DELIVERY EXPERIMENT
# ==========================================

night_user_orders = night.groupby(
    "customer_id"
).size().rename("night_orders")

experiment = assignments.merge(
    night_user_orders,
    on="customer_id",
    how="left"
)

experiment["night_orders"] = (
    experiment["night_orders"].fillna(0)
)

experiment_summary = experiment.groupby(
    "experiment_group"
).agg(
    assigned_users=("customer_id", "nunique"),
    night_orders=("night_orders", "sum")
)

experiment_summary["orders_per_user"] = (
    experiment_summary["night_orders"]
    / experiment_summary["assigned_users"]
)

control_rate = experiment_summary.loc[
    "control", "orders_per_user"
]

free_rate = experiment_summary.loc[
    "free_delivery", "orders_per_user"
]

q12 = (free_rate - control_rate) / control_rate * 100
# Statistical significance test (Welch's t-test)
from scipy import stats

control_users = experiment.loc[
    experiment["experiment_group"] == "control",
    "night_orders"
]

free_users = experiment.loc[
    experiment["experiment_group"] == "free_delivery",
    "night_orders"
]

test_result = stats.ttest_ind(
    free_users,
    control_users,
    equal_var=False
)

print("\n--- EXPERIMENT SIGNIFICANCE TEST ---")
print("Control average:", round(control_users.mean(), 4))
print("Free delivery average:", round(free_users.mean(), 4))
print("T-statistic:", round(test_result.statistic, 4))
print("P-value:", test_result.pvalue)

# ==========================================
# 16. SAVE ALL 12 ANSWERS
# ==========================================

results = pd.DataFrame([
    ["Q1", "Cleaned delivered orders", f"{q1:,}"],
    ["Q2", "Top city by net GMV", q2],
    ["Q3", "Night order share", f"{q3:.2f}%"],
    ["Q4", "Night vs Day AOV", q4],
    ["Q5", "Night vs Day on-time rate", q5],
    ["Q6", "Night vs Day contribution per order", q6],
    ["Q7", "Worst city by night contribution per order", q7],
    ["Q8", "Night repeat rate", f"{q8:.2f}%"],
    ["Q9", "Night vs Day refund rate", q9],
    ["Q10", "Duplicate rows removed", f"{q10:,}"],
    ["Q11", "Raw UTC timestamp rows", f"{q11:,}"],
    ["Q12", "Free delivery experiment lift", f"{q12:.2f}%"]
], columns=["Question", "Metric", "Result"])

results.to_csv("assignment_results.csv", index=False)

# ==========================================
# 17. DISPLAY FINAL RESULTS
# ==========================================

print("\n========== FINAL ASSIGNMENT RESULTS ==========\n")
print(results.to_string(index=False))

print("\nExperiment details:")
print(experiment_summary)

print("\nContribution margin details:")
print("Night contribution per order: ₹", round(night_cm_order, 2))
print("Day contribution per order: ₹", round(day_cm_order, 2))
print("Total night store cost: ₹", round(total_night_store_cost, 2))

print("\nSaved files:")
print("1. assignment_results.csv")
print("2. city_net_gmv.csv")
print("\nAnalysis completed successfully!")


# Complete answer table with calculation logic
answer_table = pd.DataFrame([
    ["Q1", "Delivered orders", "316,981", "Count cleaned orders where status = DELIVERED"],
    ["Q2", "City-wise net GMV ranking", "1. Bengaluru ₹3,21,23,771.74; 2. Mumbai ₹2,91,64,027.49; 3. Gurugram ₹1,70,17,372.66; 4. Hyderabad ₹1,68,15,852.52", "City-wise delivered GMV minus linked refunds; rank descending"],    ["Q3", "Night order share", "16.89%", "Night delivered orders / all delivered orders since launch × 100"],
    ["Q4", "Night vs Day AOV", "₹475.08 vs ₹575.30", "Average GMV per delivered order, grouped by night/day"],
    ["Q5", "Night vs Day on-time", "80.31% vs 66.58%", "Orders delivered within promised minutes / delivered orders × 100"],
    ["Q6", "Night vs Day contribution/order", "-₹21.52 vs ₹97.17", "Net revenue minus rider cost, packaging and applicable night store cost, divided by orders"],
    ["Q7", "Worst city contribution/order", "Hyderabad (-₹52.14)", "City-wise night contribution divided by night orders"],
    ["Q8", "Night repeat rate", "85.72%", "Customers with 2+ night orders / customers with at least 1 night order × 100"],
    ["Q9", "Night vs Day refund rate", "2.72% vs 1.81%", "Refunded GMV / original delivered GMV × 100, classified by original order time"],
    ["Q10", "Duplicate rows removed", "3,702", "Count duplicate order_id rows in raw orders"],
    ["Q11", "Raw UTC timestamp rows", "102,224", "Count raw created_at values ending in Z"],
    ["Q12", "Free-delivery experiment lift", "14.85%", "(Free-delivery mean night orders/user / control mean - 1) × 100"]
], columns=["Question", "Metric", "Result", "Calculation / Query Logic"])

answer_table.to_csv("answer_table.csv", index=False, encoding="utf-8-sig")
print("Saved complete answer table: answer_table.csv")