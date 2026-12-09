import pandas as pd

df = pd.read_csv(
    "data/raw/bakery_sales.csv"
)

print("Rows:", len(df))
print("Columns:", len(df.columns))

print("Unique transactions:",
      df["transaction_id"].nunique())

print("Unique orders:",
      df["order_id"].nunique())

print("Unique products:",
      df["product_id"].nunique())

print("Missing values:")
print(df.isnull().sum())

print("Revenue:", df["revenue"].sum())

print("Average order value:",
      df.groupby("order_id")["revenue"].sum().mean())