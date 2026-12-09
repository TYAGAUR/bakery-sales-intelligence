
import pandas as pd

from sqlalchemy import func, and_

from database.db import SessionLocal

from database.models import (
    Product,
    Order,
    OrderItem,
)


# ==================================================
# HELPER: BUILD FILTERED QUERY
# ==================================================

def get_filtered_data(
    start_date=None,
    end_date=None,
    product_id=None,
    category=None,
):
    """
    Retrieve filtered sales records from SQLite.

    Date filters are inclusive.
    """

    session = SessionLocal()

    try:

        query = (
            session.query(
                OrderItem.transaction_id,
                OrderItem.order_id,
                Order.transaction_date,
                Product.product_id,
                Product.product_name,
                Product.category,
                OrderItem.quantity,
                OrderItem.unit_price,
                OrderItem.discount,
                OrderItem.revenue,
            )
            .join(
                Order,
                OrderItem.order_id == Order.order_id,
            )
            .join(
                Product,
                OrderItem.product_id == Product.product_id,
            )
        )

        if start_date is not None:
            query = query.filter(
                Order.transaction_date >= pd.Timestamp(start_date)
            )

        if end_date is not None:
            end_exclusive = (
                pd.Timestamp(end_date).normalize()
                + pd.Timedelta(days=1)
            )

            query = query.filter(
                Order.transaction_date < end_exclusive
            )

        if product_id is not None:
            query = query.filter(
                Product.product_id == product_id
            )

        if category is not None:
            query = query.filter(
                Product.category == category
            )

        records = query.all()

        columns = [
            "transaction_id",
            "order_id",
            "transaction_date",
            "product_id",
            "product_name",
            "category",
            "quantity",
            "unit_price",
            "discount",
            "revenue",
        ]

        df = pd.DataFrame(
            records,
            columns=columns,
        )

        if not df.empty:
            df["transaction_date"] = pd.to_datetime(
                df["transaction_date"]
            )

        return df

    finally:
        session.close()


# ==================================================
# KPI ANALYTICS
# ==================================================

def get_sales_kpis(df):

    if df.empty:
        return {
            "total_revenue": 0,
            "total_orders": 0,
            "total_units": 0,
            "average_order_value": 0,
            "average_selling_price": 0,
            "average_items_per_order": 0,
        }

    total_revenue = df["revenue"].sum()

    total_orders = df["order_id"].nunique()

    total_units = df["quantity"].sum()

    average_order_value = (
        total_revenue / total_orders
        if total_orders else 0
    )

    average_selling_price = (
        total_revenue / total_units
        if total_units else 0
    )

    average_items_per_order = (
        total_units / total_orders
        if total_orders else 0
    )

    return {
        "total_revenue": round(float(total_revenue), 2),
        "total_orders": int(total_orders),
        "total_units": int(total_units),
        "average_order_value": round(
            float(average_order_value), 2
        ),
        "average_selling_price": round(
            float(average_selling_price), 2
        ),
        "average_items_per_order": round(
            float(average_items_per_order), 2
        ),
    }


# ==================================================
# DAILY SALES TRENDS
# ==================================================

def get_daily_sales(df):

    if df.empty:
        return pd.DataFrame(
            columns=["date", "revenue", "orders", "units"]
        )

    daily = (
        df.groupby(
            df["transaction_date"].dt.date
        )
        .agg(
            revenue=("revenue", "sum"),
            orders=("order_id", "nunique"),
            units=("quantity", "sum"),
        )
        .reset_index()
    )

    daily = daily.rename(
        columns={"transaction_date": "date"}
    )

    return daily.sort_values("date")


# ==================================================
# WEEKLY SALES TRENDS
# ==================================================

def get_weekly_sales(df):

    if df.empty:
        return pd.DataFrame(
            columns=["week", "revenue", "orders", "units"]
        )

    weekly = (
        df.set_index("transaction_date")
        .resample("W-MON")
        .agg(
            revenue=("revenue", "sum"),
            orders=("order_id", "nunique"),
            units=("quantity", "sum"),
        )
        .reset_index()
    )

    weekly = weekly.rename(
        columns={"transaction_date": "week"}
    )

    return weekly


# ==================================================
# CATEGORY PERFORMANCE
# ==================================================

def get_category_sales(df):

    if df.empty:
        return pd.DataFrame(
            columns=["category", "revenue", "units", "orders"]
        )

    category_sales = (
        df.groupby("category")
        .agg(
            revenue=("revenue", "sum"),
            units=("quantity", "sum"),
            orders=("order_id", "nunique"),
        )
        .reset_index()
        .sort_values(
            "revenue",
            ascending=False,
        )
    )

    return category_sales


# ==================================================
# WEEKDAY VS WEEKEND ANALYSIS
# ==================================================

def get_weekday_weekend_sales(df):

    if df.empty:
        return pd.DataFrame()

    analysis = df.copy()

    analysis["day_type"] = (
        analysis["transaction_date"]
        .dt.dayofweek
        .apply(
            lambda day:
                "Weekend" if day >= 5 else "Weekday"
        )
    )

    result = (
        analysis.groupby("day_type")
        .agg(
            revenue=("revenue", "sum"),
            orders=("order_id", "nunique"),
            units=("quantity", "sum"),
        )
        .reset_index()
    )

    result["average_order_value"] = (
        result["revenue"] / result["orders"]
    )

    return result.round(2)


# ==================================================
# HOURLY SALES ANALYSIS
# ==================================================

def get_hourly_sales(df):

    if df.empty:
        return pd.DataFrame()

    hourly = (
        df.groupby(
            df["transaction_date"].dt.hour
        )
        .agg(
            revenue=("revenue", "sum"),
            orders=("order_id", "nunique"),
        )
        .reset_index()
    )

    hourly = hourly.rename(
        columns={"transaction_date": "hour"}
    )

    return hourly


# ==================================================
# AVAILABLE FILTER VALUES
# ==================================================

def get_filter_options():

    session = SessionLocal()

    try:

        products = (
            session.query(Product)
            .order_by(Product.product_name)
            .all()
        )

        categories = (
            session.query(Product.category)
            .distinct()
            .order_by(Product.category)
            .all()
        )

        dates = session.query(
            func.min(Order.transaction_date),
            func.max(Order.transaction_date),
        ).one()

        return {
            "products": [
                {
                    "id": p.product_id,
                    "name": p.product_name,
                }
                for p in products
            ],

            "categories": [
                row[0] for row in categories
            ],

            "min_date": pd.Timestamp(dates[0]).date(),
            "max_date": pd.Timestamp(dates[1]).date(),
        }

    finally:
        session.close()


# ==================================================
# SALES PERIOD COMPARISON
# ==================================================

def get_period_comparison(
    current_df,
    previous_df,
):

    def calculate_metrics(df):

        if df.empty:
            return {
                "revenue": 0,
                "orders": 0,
                "units": 0,
                "aov": 0,
            }

        revenue = float(df["revenue"].sum())
        orders = int(df["order_id"].nunique())
        units = int(df["quantity"].sum())

        aov = (
            revenue / orders
            if orders > 0 else 0
        )

        return {
            "revenue": revenue,
            "orders": orders,
            "units": units,
            "aov": aov,
        }

    current = calculate_metrics(current_df)
    previous = calculate_metrics(previous_df)

    def percentage_change(current_value, previous_value):

        if previous_value == 0:
            return None

        return round(
            (
                (current_value - previous_value)
                / previous_value
            ) * 100,
            2,
        )

    return {
        "current": current,
        "previous": previous,

        "revenue_change": percentage_change(
            current["revenue"],
            previous["revenue"],
        ),

        "orders_change": percentage_change(
            current["orders"],
            previous["orders"],
        ),

        "units_change": percentage_change(
            current["units"],
            previous["units"],
        ),

        "aov_change": percentage_change(
            current["aov"],
            previous["aov"],
        ),

        "revenue_difference": round(
            current["revenue"] - previous["revenue"],
            2,
        ),
    }
