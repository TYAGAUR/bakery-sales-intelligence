
import matplotlib.pyplot as plt
import streamlit as st


def render_product_distribution(df):

    if df.empty:
        st.info("No product data available.")
        return

    product_sales = (
        df.groupby("product_name")["quantity"]
        .sum()
        .sort_values(ascending=True)
    )

    fig, ax = plt.subplots(figsize=(10, 7))

    ax.barh(
        product_sales.index,
        product_sales.values,
    )

    ax.set_title("Product Sales Distribution")

    ax.set_xlabel("Units Sold")

    ax.set_ylabel("Product")

    ax.grid(
        axis="x",
        alpha=0.25,
    )

    fig.tight_layout()

    st.pyplot(
        fig,
        use_container_width=True,
    )

    plt.close(fig)


def render_revenue_distribution(df):

    if df.empty:
        st.info("No revenue data available.")
        return

    fig, ax = plt.subplots(figsize=(9, 5))

    ax.hist(
        df["revenue"],
        bins=30,
        edgecolor="black",
    )

    ax.set_title("Transaction Revenue Distribution")

    ax.set_xlabel("Revenue (₹)")

    ax.set_ylabel("Frequency")

    ax.grid(
        axis="y",
        alpha=0.25,
    )

    fig.tight_layout()

    st.pyplot(
        fig,
        use_container_width=True,
    )

    plt.close(fig)


def render_weekday_weekend_units(df):

    if df.empty:
        st.info("No sales data available.")
        return

    analysis = df.copy()

    analysis["day_type"] = (
        analysis["transaction_date"]
        .dt.dayofweek
        .apply(
            lambda day:
                "Weekend" if day >= 5 else "Weekday"
        )
    )

    summary = (
        analysis.groupby("day_type")["quantity"]
        .sum()
        .reindex(["Weekday", "Weekend"])
    )

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.bar(
        summary.index,
        summary.values,
        width=0.5,
    )

    ax.set_title("Units Sold: Weekday vs Weekend")

    ax.set_xlabel("Day Type")

    ax.set_ylabel("Units Sold")

    ax.grid(
        axis="y",
        alpha=0.25,
    )

    fig.tight_layout()

    st.pyplot(
        fig,
        use_container_width=True,
    )

    plt.close(fig)


def render_category_performance(df):

    if df.empty:
        st.info("No category data available.")
        return

    category_sales = (
        df.groupby("category")["revenue"]
        .sum()
        .sort_values()
    )

    fig, ax = plt.subplots(figsize=(9, 5))

    ax.barh(
        category_sales.index,
        category_sales.values,
    )

    ax.set_title("Category Revenue Comparison")

    ax.set_xlabel("Revenue (₹)")

    ax.set_ylabel("Category")

    ax.grid(
        axis="x",
        alpha=0.25,
    )

    fig.tight_layout()

    st.pyplot(
        fig,
        use_container_width=True,
    )

    plt.close(fig)
