
import pandas as pd


# ==================================================
# PRODUCT PERFORMANCE
# ==================================================

def get_product_performance(df):

    if df.empty:
        return pd.DataFrame()

    products = (
        df.groupby(
            [
                "product_id",
                "product_name",
                "category",
            ]
        )
        .agg(
            units_sold=("quantity", "sum"),
            revenue=("revenue", "sum"),
            orders=("order_id", "nunique"),
            average_price=("unit_price", "mean"),
        )
        .reset_index()
    )

    total_revenue = products["revenue"].sum()

    products["revenue_contribution"] = (
        products["revenue"] / total_revenue * 100
        if total_revenue > 0 else 0
    )

    products["revenue_per_order"] = (
        products["revenue"] / products["orders"]
    )

    return products.sort_values(
        "revenue",
        ascending=False,
    ).round(2)


# ==================================================
# TOP PRODUCTS BY REVENUE
# ==================================================

def get_top_revenue_products(df, limit=10):

    products = get_product_performance(df)

    return products.head(limit)


# ==================================================
# TOP PRODUCTS BY QUANTITY
# ==================================================

def get_best_selling_products(df, limit=10):

    products = get_product_performance(df)

    return products.sort_values(
        "units_sold",
        ascending=False,
    ).head(limit)


# ==================================================
# SLOW-MOVING PRODUCTS
# ==================================================

def get_slow_moving_products(df, limit=10):

    products = get_product_performance(df)

    if products.empty:
        return products

    return products.sort_values(
        ["units_sold", "revenue"],
        ascending=[True, True],
    ).head(limit)


# ==================================================
# PRODUCT PERFORMANCE CLASSIFICATION
# ==================================================

def classify_products(df):

    products = get_product_performance(df)

    if products.empty:
        return products

    revenue_threshold = products[
        "revenue"
    ].quantile(0.75)

    quantity_threshold = products[
        "units_sold"
    ].quantile(0.25)

    products["performance_status"] = "Average"

    products.loc[
        products["revenue"] >= revenue_threshold,
        "performance_status",
    ] = "High Revenue"

    products.loc[
        products["units_sold"] <= quantity_threshold,
        "performance_status",
    ] = "Slow Moving"

    return products
