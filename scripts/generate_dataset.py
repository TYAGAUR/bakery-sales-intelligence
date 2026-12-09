
import os
import numpy as np
import pandas as pd

# ==================================================
# CONFIGURATION
# ==================================================

NUM_RECORDS = 20_000

START_DATE = "2024-01-01"
END_DATE = "2025-12-31"

OUTPUT_FILE = "data/raw/bakery_sales.csv"

RANDOM_SEED = 42

rng = np.random.default_rng(RANDOM_SEED)


# ==================================================
# PRODUCT CATALOG
# ==================================================

products = [
    ("P001", "White Bread", "Bread", 40, 12),
    ("P002", "Whole Wheat Bread", "Bread", 55, 10),
    ("P003", "Multigrain Bread", "Bread", 75, 6),
    ("P004", "Garlic Bread", "Bread", 90, 3),
    ("P005", "Croissant", "Pastry", 65, 10),
    ("P006", "Chocolate Croissant", "Pastry", 85, 6),
    ("P007", "Blueberry Muffin", "Pastry", 70, 5),
    ("P008", "Chocolate Muffin", "Pastry", 75, 6),
    ("P009", "Chocolate Cake", "Cake", 650, 2),
    ("P010", "Black Forest Cake", "Cake", 850, 2),
    ("P011", "Red Velvet Cake", "Cake", 950, 1),
    ("P012", "Vanilla Cupcake", "Cake", 55, 5),
    ("P013", "Chocolate Chip Cookies", "Cookies", 120, 6),
    ("P014", "Oatmeal Cookies", "Cookies", 110, 3),
    ("P015", "Butter Cookies", "Cookies", 100, 4),
    ("P016", "Cinnamon Roll", "Pastry", 80, 4),
    ("P017", "Donut", "Pastry", 45, 9),
    ("P018", "Chocolate Donut", "Pastry", 60, 5),
    ("P019", "Cheese Sandwich", "Savory", 110, 5),
    ("P020", "Veg Puff", "Savory", 35, 8),
    ("P021", "Paneer Puff", "Savory", 50, 4),
    ("P022", "Chicken Sandwich", "Savory", 150, 3),
    ("P023", "Brownie", "Dessert", 90, 5),
    ("P024", "Cheesecake Slice", "Dessert", 160, 2),
    ("P025", "Apple Pie", "Dessert", 140, 2),
]

product_df = pd.DataFrame(
    products,
    columns=[
        "product_id",
        "product_name",
        "category",
        "unit_price",
        "popularity",
    ],
)

product_probabilities = (
    product_df["popularity"].to_numpy(dtype=float)
)

product_probabilities /= product_probabilities.sum()


# ==================================================
# GENERATE ORDER SIZES
# ==================================================

# Each order contains 1 to 3 product lines.
# Generate sizes until we reach exactly NUM_RECORDS.

order_sizes = []
remaining_records = NUM_RECORDS

while remaining_records > 0:

    size = int(
        rng.choice(
            [1, 2, 3],
            p=[0.55, 0.35, 0.10],
        )
    )

    size = min(size, remaining_records)

    order_sizes.append(size)

    remaining_records -= size


NUM_ORDERS = len(order_sizes)

print(f"Generating {NUM_RECORDS:,} transaction rows...")
print(f"Generating {NUM_ORDERS:,} orders...")


# ==================================================
# GENERATE ORDER DATES AND TIMES
# ==================================================

dates = pd.date_range(
    start=START_DATE,
    end=END_DATE,
    freq="D",
)

day_weights = np.where(
    dates.dayofweek >= 5,
    1.6,
    1.0,
)

season_weights = np.ones(len(dates))

for i, date in enumerate(dates):

    # December holiday demand
    if date.month == 12:
        season_weights[i] *= 1.5

    # Valentine's Day
    if date.month == 2 and 10 <= date.day <= 15:
        season_weights[i] *= 1.4

    # Approximate festive season
    if date.month in [10, 11]:
        season_weights[i] *= 1.25

date_weights = day_weights * season_weights
date_weights /= date_weights.sum()

order_dates = rng.choice(
    dates.to_numpy(),
    size=NUM_ORDERS,
    p=date_weights,
)

# Bakery peak hours: morning and evening.

hour_weights = np.array([
    1, 1, 1, 1, 2, 4,
    8, 12, 10, 7, 5, 6,
    7, 6, 5, 5, 7, 10,
    12, 10, 7, 4, 2, 1,
], dtype=float)

hour_weights /= hour_weights.sum()

order_hours = rng.choice(
    np.arange(24),
    size=NUM_ORDERS,
    p=hour_weights,
)

order_minutes = rng.integers(
    0,
    60,
    size=NUM_ORDERS,
)

order_seconds = rng.integers(
    0,
    60,
    size=NUM_ORDERS,
)

order_timestamps = (
    pd.to_datetime(order_dates)
    + pd.to_timedelta(order_hours, unit="h")
    + pd.to_timedelta(order_minutes, unit="m")
    + pd.to_timedelta(order_seconds, unit="s")
)


# ==================================================
# GENERATE TRANSACTION ROWS
# ==================================================

records = []

transaction_id = 1

for order_index, order_size in enumerate(order_sizes):

    order_id = f"ORD{100001 + order_index}"

    order_timestamp = order_timestamps[order_index]

    # Select products for this order.
    selected_indices = rng.choice(
        len(product_df),
        size=order_size,
        replace=True,
        p=product_probabilities,
    )

    for product_index in selected_indices:

        product = product_df.iloc[product_index]

        quantity = int(
            rng.choice(
                [1, 2, 3, 4, 5],
                p=[0.55, 0.25, 0.12, 0.06, 0.02],
            )
        )

        unit_price = float(product["unit_price"])

        discount = float(
            rng.choice(
                [0.00, 0.05, 0.10, 0.15, 0.20],
                p=[0.70, 0.12, 0.10, 0.06, 0.02],
            )
        )

        gross_revenue = quantity * unit_price

        revenue = gross_revenue * (1 - discount)

        records.append({
            "transaction_id": transaction_id,
            "order_id": order_id,
            "transaction_date": order_timestamp,
            "product_id": product["product_id"],
            "product_name": product["product_name"],
            "category": product["category"],
            "quantity": quantity,
            "unit_price": unit_price,
            "discount": discount,
            "revenue": round(revenue, 2),
        })

        transaction_id += 1


# ==================================================
# CREATE DATAFRAME
# ==================================================

df = pd.DataFrame(records)

df = df.sort_values(
    ["transaction_date", "order_id"]
).reset_index(drop=True)


# ==================================================
# DATA VALIDATION
# ==================================================

assert len(df) == NUM_RECORDS

assert df["transaction_id"].is_unique

assert df["order_id"].nunique() == NUM_ORDERS

assert df["transaction_date"].notna().all()

assert df["product_id"].notna().all()

assert df["quantity"].gt(0).all()

assert df["unit_price"].gt(0).all()

assert df["revenue"].ge(0).all()

# All rows within an order must have the same timestamp.
timestamps_per_order = (
    df.groupby("order_id")["transaction_date"]
    .nunique()
)

assert timestamps_per_order.max() == 1

# All generated dates must fall within the requested period.
assert df["transaction_date"].min() >= pd.Timestamp(START_DATE)

assert df["transaction_date"].max() < (
    pd.Timestamp(END_DATE) + pd.Timedelta(days=1)
)


# ==================================================
# SAVE DATASET
# ==================================================

os.makedirs(
    os.path.dirname(OUTPUT_FILE),
    exist_ok=True,
)

df.to_csv(
    OUTPUT_FILE,
    index=False,
)


# ==================================================
# DISPLAY DATASET SUMMARY
# ==================================================

print("\nDataset generated successfully!")

print(f"Transaction rows: {len(df):,}")

print(f"Unique orders: {df['order_id'].nunique():,}")

print(f"Unique products: {df['product_id'].nunique():,}")

print(f"Total data values: {df.size:,}")

print(
    f"Total revenue: ₹{df['revenue'].sum():,.2f}"
)

print(
    f"Date range: "
    f"{df['transaction_date'].min()} to "
    f"{df['transaction_date'].max()}"
)

print("\nDataset preview:")

print(df.head(10).to_string(index=False))

print("\nOrders with multiple products:")

print(
    df.groupby("order_id")
    .size()
    .value_counts()
    .sort_index()
)

print(f"\nSaved to: {OUTPUT_FILE}")
