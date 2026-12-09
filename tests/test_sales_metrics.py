
from services.sales_service import (
    get_filtered_data,
    get_sales_kpis,
    get_daily_sales,
    get_weekly_sales,
    get_category_sales,
    get_weekday_weekend_sales,
    get_hourly_sales,
    get_filter_options,
)

from services.product_service import (
    get_product_performance,
    get_top_revenue_products,
    get_best_selling_products,
    get_slow_moving_products,
    classify_products,
)


# ==================================================
# LOAD SALES DATA
# ==================================================

print("\nLoading sales data...")

df = get_filtered_data()

assert not df.empty

print("Total transaction rows:", len(df))


# ==================================================
# TEST KPI ANALYTICS
# ==================================================

print("\nSALES KPIs")

kpis = get_sales_kpis(df)

for key, value in kpis.items():
    print(f"{key}: {value}")

assert kpis["total_revenue"] > 0
assert kpis["total_orders"] > 0
assert kpis["total_units"] > 0


# ==================================================
# TEST SALES TRENDS
# ==================================================

daily = get_daily_sales(df)

weekly = get_weekly_sales(df)

print("\nDaily records:", len(daily))

print("Weekly records:", len(weekly))

assert not daily.empty
assert not weekly.empty


# ==================================================
# TEST CATEGORY PERFORMANCE
# ==================================================

categories = get_category_sales(df)

print("\nCATEGORY PERFORMANCE")

print(categories.to_string(index=False))

assert not categories.empty


# ==================================================
# TEST WEEKDAY VS WEEKEND
# ==================================================

week_comparison = get_weekday_weekend_sales(df)

print("\nWEEKDAY VS WEEKEND")

print(week_comparison.to_string(index=False))

assert set(week_comparison["day_type"]) == {
    "Weekday",
    "Weekend",
}


# ==================================================
# TEST HOURLY SALES
# ==================================================

hourly = get_hourly_sales(df)

print("\nHourly sales records:", len(hourly))


# ==================================================
# TEST PRODUCT ANALYTICS
# ==================================================

products = get_product_performance(df)

top_revenue = get_top_revenue_products(df)

best_selling = get_best_selling_products(df)

slow_moving = get_slow_moving_products(df)

classified = classify_products(df)

print("\nTOP REVENUE PRODUCTS")

print(
    top_revenue[
        ["product_name", "units_sold", "revenue"]
    ].to_string(index=False)
)

print("\nBEST SELLING PRODUCTS")

print(
    best_selling[
        ["product_name", "units_sold", "revenue"]
    ].to_string(index=False)
)

print("\nSLOW MOVING PRODUCTS")

print(
    slow_moving[
        ["product_name", "units_sold", "revenue"]
    ].to_string(index=False)
)

assert len(top_revenue) <= 10
assert len(best_selling) <= 10
assert len(slow_moving) <= 10

assert len(products) == 25
assert len(classified) == 25


# ==================================================
# TEST FILTER OPTIONS
# ==================================================

filters = get_filter_options()

print("\nAVAILABLE FILTERS")

print("Products:", len(filters["products"]))

print("Categories:", filters["categories"])

print("Minimum date:", filters["min_date"])

print("Maximum date:", filters["max_date"])


# ==================================================
# TEST DATE FILTERING
# ==================================================

filtered_df = get_filtered_data(
    start_date="2025-01-01",
    end_date="2025-06-30",
)

assert not filtered_df.empty

assert filtered_df["transaction_date"].min() >= (
    __import__("pandas").Timestamp("2025-01-01")
)

assert filtered_df["transaction_date"].max() < (
    __import__("pandas").Timestamp("2025-07-01")
)


# ==================================================
# FINAL RESULT
# ==================================================

print("\n===================================")
print("ALL ANALYTICS TESTS COMPLETED")
print("===================================")
