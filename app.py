
import streamlit as st
import pandas as pd
from datetime import timedelta
from datetime import timedelta

from services.sales_service import (
    get_filtered_data,
    get_sales_kpis,
    get_daily_sales,
    get_weekly_sales,
    get_category_sales,
    get_weekday_weekend_sales,
    get_hourly_sales,
    get_filter_options,
    get_period_comparison,
)

from services.product_service import (
    get_product_performance,
    get_top_revenue_products,
    get_best_selling_products,
    get_slow_moving_products,
    classify_products,
)

from services.insights_service import generate_business_insights

from components.filters import render_filters

from components.kpi_cards import render_kpi_cards

from services.sales_service import get_period_comparison

from components.comparison_cards import render_comparison_cards

from components.plotly_charts import (
    daily_revenue_chart,
    weekly_revenue_chart,
    category_revenue_chart,
    top_products_chart,
    weekday_weekend_chart,
    hourly_sales_chart,
)

from components.matplotlib_charts import (
    render_product_distribution,
    render_revenue_distribution,
    render_weekday_weekend_units,
    render_category_performance,
)


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Bakery Sales Intelligence",
    page_icon="🥐",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown(
    """
    <style>

    .main {
        background-color: #f8f9fb;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    h1 {
        color: #27364b;
    }

    h2, h3 {
        color: #35465e;
    }

    [data-testid="stMetric"] {
        background-color: white;
        border: 1px solid #e6e9ef;
        padding: 18px;
        border-radius: 12px;
    }

    [data-testid="stSidebar"] {
        background-color: #f0f2f6;
    }

    
/* Sidebar text visibility */
section[data-testid="stSidebar"] {
    background-color: #f1f5f9;
}

section[data-testid="stSidebar"] * {
    color: #1e293b !important;
}

/* KPI card text visibility */
div[data-testid="stMetricLabel"] {
    color: #475569 !important;
}

div[data-testid="stMetricValue"] {
    color: #0f172a !important;
}

div[data-testid="stMetricDelta"] {
    color: #475569 !important;
}

/* Main dashboard headings */
.main h1,
.main h2,
.main h3 {
    color: #f8fafc;
}

/* General sidebar labels */
section[data-testid="stSidebar"] label {
    color: #1e293b !important;
}


/* =================================
   SIDEBAR FILTER CONTRAST
================================= */

section[data-testid="stSidebar"] {
    background-color: #f1f5f9 !important;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label {
    color: #1e293b !important;
}

/* Date input */
section[data-testid="stSidebar"] input {
    background-color: #ffffff !important;
    color: #1e293b !important;
    border: 1px solid #cbd5e1 !important;
}

/* Dropdowns */
section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
    background-color: #ffffff !important;
    color: #1e293b !important;
    border-color: #cbd5e1 !important;
}

section[data-testid="stSidebar"] div[data-baseweb="select"] span {
    color: #1e293b !important;
}

/* =================================
   KPI CARD TEXT
================================= */

div[data-testid="stMetric"] {
    background-color: #ffffff !important;
}

div[data-testid="stMetric"] label,
div[data-testid="stMetric"] label *,
div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] *,
div[data-testid="stMetricValue"],
div[data-testid="stMetricValue"] * {
    color: #0f172a !important;
    opacity: 1 !important;
}

/* KPI labels */
div[data-testid="stMetricLabel"] {
    font-weight: 600 !important;
}

/* KPI values */
div[data-testid="stMetricValue"] {
    font-weight: 600 !important;
}

    </style>
    """,
    unsafe_allow_html=True,
)


# ==================================================
# HEADER
# ==================================================

st.title("🥐 Bakery Sales Intelligence")

st.markdown(
    """
    **Sales Analytics & Business Performance Dashboard**

    Analyze bakery revenue, order trends, product performance,
    and customer purchasing patterns.
    """
)

st.divider()


# ==================================================
# SIDEBAR FILTERS
# ==================================================

filters = render_filters()

if filters is None:
    st.stop()


# ==================================================
# LOAD FILTERED SALES DATA
# ==================================================

@st.cache_data(ttl=300)
def load_sales_data(
    start_date,
    end_date,
    product_id,
    category,
):

    return get_filtered_data(
        start_date=start_date,
        end_date=end_date,
        product_id=product_id,
        category=category,
    )


df = load_sales_data(
    filters["start_date"],
    filters["end_date"],
    filters["product_id"],
    filters["category"],
)

# ==================================================
# PREVIOUS PERIOD CALCULATION
# ==================================================

start_date = filters["start_date"]
end_date = filters["end_date"]

# Calculate the number of days in the selected period
period_days = (end_date - start_date).days + 1

# Calculate the immediately preceding period
previous_end_date = start_date - timedelta(days=1)
previous_start_date = previous_end_date - timedelta(days=period_days - 1)

# Fetch previous-period sales data using the same filters
previous_df = load_sales_data(
    previous_start_date,
    previous_end_date,
    filters["product_id"],
    filters["category"],
)

# ==================================================
# PREVIOUS PERIOD DATE CALCULATION
# ==================================================

start_date = filters["start_date"]
end_date = filters["end_date"]

# Calculate the number of selected days
period_days = (end_date - start_date).days + 1

# Calculate previous period dates
previous_end_date = start_date - timedelta(days=1)

previous_start_date = (
    previous_end_date - timedelta(days=period_days - 1)
)

# ==================================================
# LOAD PREVIOUS PERIOD SALES DATA
# ==================================================

previous_df = load_sales_data(
    previous_start_date,
    previous_end_date,
    filters["product_id"],
    filters["category"],
)

# ==================================================
# EMPTY DATA CHECK
# ==================================================

if df.empty:

    st.warning(
        "No sales records found for the selected filters."
    )

    st.stop()



# ==================================================
# ANALYTICS DATA PREPARATION
# ==================================================

daily = get_daily_sales(df)
weekly = get_weekly_sales(df)
category = get_category_sales(df)
product_performance = get_product_performance(df)
slow_moving = get_slow_moving_products(df, limit=10)
weekday_weekend = get_weekday_weekend_sales(df)
hourly = get_hourly_sales(df)

# ==================================================
# PERIOD COMPARISON
# ==================================================

comparison = get_period_comparison(
    current_df=df,
    previous_df=previous_df,
)

business_insights = generate_business_insights(
    daily=daily,
    category=category,
    product_performance=product_performance,
    weekday_weekend=weekday_weekend,
    hourly=hourly,
    slow_moving=slow_moving,
)

# ==================================================
# KPI SECTION
# ==================================================

kpis = get_sales_kpis(df)

render_kpi_cards(kpis)

# ==================================================
# SALES PERIOD COMPARISON
# ==================================================

render_comparison_cards(comparison)

st.divider()


# ==================================================
# BUSINESS INSIGHTS
# ==================================================

st.markdown("---")
st.subheader("Business Insights")
st.caption(
    "Automatically generated observations from the selected sales data."
)

if business_insights:

    insight_columns = st.columns(2)

    for index, insight in enumerate(business_insights):

        with insight_columns[index % 2]:

            if insight["type"] == "success":
                st.success(
                    f"**{insight['title']}**\n\n"
                    f"{insight['message']}"
                )

            elif insight["type"] == "warning":
                st.warning(
                    f"**{insight['title']}**\n\n"
                    f"{insight['message']}"
                )

            else:
                st.info(
                    f"**{insight['title']}**\n\n"
                    f"{insight['message']}"
                )

else:
    st.info(
        "No business insights available for the selected filters."
    )


st.divider()


# ==================================================
# SALES OVERVIEW
# ==================================================

st.plotly_chart(
    daily_revenue_chart(daily),
    use_container_width=True,
)

st.plotly_chart(
    weekly_revenue_chart(weekly),
    use_container_width=True,
)


# ==================================================
# CATEGORY ANALYSIS
# ==================================================

st.plotly_chart(
    category_revenue_chart(category),
    use_container_width=True,
)


# ==================================================
# PRODUCT PERFORMANCE
# ==================================================

st.plotly_chart(
    top_products_chart(product_performance),
    use_container_width=True,
)


# ==================================================
# SLOW-MOVING PRODUCTS
# ==================================================

st.subheader("Slow-Moving Products")

st.caption(
    "Products with the lowest sales quantities "
    "during the selected period."
)

st.dataframe(
    slow_moving[
        [
            "product_name",
            "category",
            "units_sold",
            "revenue",
            "orders",
        ]
    ],
    use_container_width=True,
    hide_index=True,
)


# ==================================================
# PRODUCT CLASSIFICATION
# ==================================================

st.subheader("Product Performance Classification")

classification = classify_products(df)

st.dataframe(
    classification[
        [
            "product_name",
            "category",
            "units_sold",
            "revenue",
            "revenue_contribution",
            "performance_status",
        ]
    ],
    use_container_width=True,
    hide_index=True,
)


# ==================================================
# WEEKDAY VS WEEKEND ANALYSIS
# ==================================================

st.plotly_chart(
    weekday_weekend_chart(weekday_weekend),
    use_container_width=True,
)


# ==================================================
# HOURLY SALES ANALYSIS
# ==================================================

st.plotly_chart(
    hourly_sales_chart(hourly),
    use_container_width=True,
)

# ==================================================
# MATPLOTLIB STATISTICAL ANALYSIS
# ==================================================

st.divider()

st.header("Statistical Sales Analysis")

col1, col2 = st.columns(2)

with col1:

    render_product_distribution(df)

with col2:

    render_revenue_distribution(df)


# ==================================================
# RAW DATA
# ==================================================

st.divider()

st.header("Transaction Details")

st.caption(
    "Explore and download the filtered transaction records."
)

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True,
)

csv_data = df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download Sales Data CSV",
    data=csv_data,
    file_name="bakery_sales_filtered.csv",
    mime="text/csv",
)


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "Bakery Sales Intelligence | "
    "Built with Python, Streamlit, SQLite, "
    "SQLAlchemy, Pandas, Plotly and Matplotlib."
)
