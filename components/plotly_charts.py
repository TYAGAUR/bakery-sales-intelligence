
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


# ==================================================
# COMMON CHART STYLING
# ==================================================

CHART_TEMPLATE = "plotly_white"

COLORS = {
    "blue": "#2563EB",
    "green": "#16A34A",
    "orange": "#F59E0B",
    "purple": "#7C3AED",
    "red": "#DC2626",
    "teal": "#0D9488",
}


def _empty_chart(message="No data available for the selected filters."):

    fig = go.Figure()

    fig.add_annotation(
        text=message,
        x=0.5,
        y=0.5,
        xref="paper",
        yref="paper",
        showarrow=False,
        font=dict(size=15, color="#64748B"),
    )

    fig.update_layout(
        template=CHART_TEMPLATE,
        height=350,
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        margin=dict(l=30, r=30, t=50, b=30),
    )

    return fig


def _style_chart(fig, height=400):

    fig.update_layout(
        template=CHART_TEMPLATE,
        height=height,
        margin=dict(l=30, r=30, t=65, b=40),
        title_font=dict(size=18, color="#1E293B"),
        font=dict(
            family="Arial",
            size=12,
            color="#475569",
        ),
        paper_bgcolor="white",
        plot_bgcolor="white",
        hoverlabel=dict(
            bgcolor="white",
            font_size=12,
            font_family="Arial",
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
        ),
    )

    fig.update_xaxes(
        showgrid=False,
        linecolor="#E2E8F0",
    )

    fig.update_yaxes(
        gridcolor="#E2E8F0",
        zerolinecolor="#E2E8F0",
    )

    return fig


# ==================================================
# 1. DAILY REVENUE TREND
# Input: get_daily_sales(df)
# Columns: date, revenue, orders, units
# ==================================================

def daily_revenue_chart(df):

    if df.empty:
        return _empty_chart()

    chart_data = df.copy()

    chart_data["date"] = pd.to_datetime(
        chart_data["date"]
    )

    fig = px.line(
        chart_data,
        x="date",
        y="revenue",
        markers=True,
        title="Daily Revenue Trend",
        labels={
            "date": "Transaction Date",
            "revenue": "Revenue (₹)",
        },
        hover_data={
            "orders": True,
            "units": True,
            "revenue": ":,.2f",
        },
    )

    fig.update_traces(
        line=dict(
            color=COLORS["blue"],
            width=3,
        ),
        marker=dict(size=6),
        hovertemplate=(
            "Date: %{x|%d %b %Y}<br>"
            "Revenue: ₹%{y:,.2f}<br>"
            "Orders: %{customdata[0]}<br>"
            "Units Sold: %{customdata[1]}"
            "<extra></extra>"
        ),
    )

    fig.update_yaxes(
        title="Revenue (₹)",
        tickprefix="₹",
        separatethousands=True,
    )

    fig.update_xaxes(
        title="Date",
        tickformat="%b %Y",
    )

    return _style_chart(fig)


# ==================================================
# 2. WEEKLY REVENUE TREND
# Input: get_weekly_sales(df)
# Columns: week, revenue, orders, units
# ==================================================

def weekly_revenue_chart(df):

    if df.empty:
        return _empty_chart()

    chart_data = df.copy()

    chart_data["week"] = pd.to_datetime(
        chart_data["week"]
    )

    fig = px.bar(
        chart_data,
        x="week",
        y="revenue",
        title="Weekly Revenue Performance",
        labels={
            "week": "Week",
            "revenue": "Revenue (₹)",
        },
        hover_data={
            "orders": True,
            "units": True,
            "revenue": ":,.2f",
        },
    )

    fig.update_traces(
        marker_color=COLORS["teal"],
        hovertemplate=(
            "Week: %{x|%d %b %Y}<br>"
            "Revenue: ₹%{y:,.2f}"
            "<extra></extra>"
        ),
    )

    fig.update_yaxes(
        title="Revenue (₹)",
        tickprefix="₹",
        separatethousands=True,
    )

    fig.update_xaxes(title="Week Starting")

    return _style_chart(fig)


# ==================================================
# 3. CATEGORY REVENUE ANALYSIS
# Input: get_category_sales(df)
# Columns: category, revenue, units, orders
# ==================================================

def category_revenue_chart(df):

    if df.empty:
        return _empty_chart()

    chart_data = df.sort_values(
        "revenue",
        ascending=True,
    )

    fig = px.bar(
        chart_data,
        x="revenue",
        y="category",
        orientation="h",
        title="Revenue by Product Category",
        labels={
            "revenue": "Revenue (₹)",
            "category": "Product Category",
        },
        color="revenue",
        color_continuous_scale="Blues",
        hover_data={
            "units": True,
            "orders": True,
            "revenue": ":,.2f",
        },
    )

    fig.update_layout(
        coloraxis_showscale=False,
    )

    fig.update_traces(
        hovertemplate=(
            "Category: %{y}<br>"
            "Revenue: ₹%{x:,.2f}"
            "<extra></extra>"
        ),
    )

    fig.update_xaxes(
        title="Revenue (₹)",
        tickprefix="₹",
        separatethousands=True,
    )

    fig.update_yaxes(title="Category")

    return _style_chart(fig)


# ==================================================
# 4. TOP PRODUCTS BY REVENUE
# Input: get_product_performance(df)
# Columns: product_name, revenue, units_sold, orders
# ==================================================

def top_products_chart(df, limit=10):

    if df.empty:
        return _empty_chart()

    chart_data = (
        df.sort_values(
            "revenue",
            ascending=False,
        )
        .head(limit)
        .sort_values(
            "revenue",
            ascending=True,
        )
    )

    fig = px.bar(
        chart_data,
        x="revenue",
        y="product_name",
        orientation="h",
        title=f"Top {limit} Products by Revenue",
        labels={
            "revenue": "Revenue (₹)",
            "product_name": "Product",
        },
        color="revenue",
        color_continuous_scale="Teal",
        hover_data={
            "units_sold": True,
            "orders": True,
            "revenue": ":,.2f",
        },
    )

    fig.update_layout(
        coloraxis_showscale=False,
    )

    fig.update_traces(
        hovertemplate=(
            "Product: %{y}<br>"
            "Revenue: ₹%{x:,.2f}"
            "<extra></extra>"
        ),
    )

    fig.update_xaxes(
        title="Revenue (₹)",
        tickprefix="₹",
        separatethousands=True,
    )

    fig.update_yaxes(title="Product")

    return _style_chart(fig, height=450)


# ==================================================
# 5. WEEKDAY VS WEEKEND ANALYSIS
# Input: get_weekday_weekend_sales(df)
# Columns: day_type, revenue, orders, units,
#          average_order_value
# ==================================================

def weekday_weekend_chart(df):

    if df.empty:
        return _empty_chart()

    chart_data = df.copy()

    # Keep weekday before weekend.
    order = ["Weekday", "Weekend"]

    chart_data["day_type"] = pd.Categorical(
        chart_data["day_type"],
        categories=order,
        ordered=True,
    )

    chart_data = chart_data.sort_values("day_type")

    fig = go.Figure()

    fig.add_trace(
        go.Bar(
            x=chart_data["day_type"],
            y=chart_data["revenue"],
            name="Revenue",
            marker_color=COLORS["blue"],
            customdata=chart_data[
                ["orders", "units", "average_order_value"]
            ].to_numpy(),
            hovertemplate=(
                "Day Type: %{x}<br>"
                "Revenue: ₹%{y:,.2f}<br>"
                "Orders: %{customdata[0]}<br>"
                "Units: %{customdata[1]}<br>"
                "Average Order Value: ₹%{customdata[2]:,.2f}"
                "<extra></extra>"
            ),
        )
    )

    fig.add_trace(
        go.Scatter(
            x=chart_data["day_type"],
            y=chart_data["average_order_value"],
            name="Average Order Value",
            mode="lines+markers",
            line=dict(
                color=COLORS["orange"],
                width=3,
            ),
            marker=dict(size=10),
            yaxis="y2",
            hovertemplate=(
                "Day Type: %{x}<br>"
                "Average Order Value: ₹%{y:,.2f}"
                "<extra></extra>"
            ),
        )
    )

    fig.update_layout(
        title="Weekday vs Weekend Sales",
        xaxis_title="Day Type",
        yaxis=dict(
            title="Revenue (₹)",
            tickprefix="₹",
            separatethousands=True,
        ),
        yaxis2=dict(
            title="Average Order Value (₹)",
            tickprefix="₹",
            overlaying="y",
            side="right",
            showgrid=False,
        ),
        barmode="group",
    )

    return _style_chart(fig)


# ==================================================
# 6. HOURLY SALES ANALYSIS
# Input: get_hourly_sales(df)
# Columns: hour, revenue, orders
# ==================================================

def hourly_sales_chart(df):

    if df.empty:
        return _empty_chart()

    chart_data = df.copy()

    chart_data["hour"] = chart_data["hour"].astype(int)

    chart_data = chart_data.sort_values("hour")

    chart_data["hour_label"] = chart_data["hour"].apply(
        lambda hour: f"{hour:02d}:00"
    )

    fig = px.bar(
        chart_data,
        x="hour_label",
        y="revenue",
        title="Hourly Revenue Distribution",
        labels={
            "hour_label": "Hour of Day",
            "revenue": "Revenue (₹)",
        },
        hover_data={
            "orders": True,
            "revenue": ":,.2f",
        },
    )

    fig.update_traces(
        marker_color=COLORS["purple"],
        hovertemplate=(
            "Hour: %{x}<br>"
            "Revenue: ₹%{y:,.2f}"
            "<extra></extra>"
        ),
    )

    fig.update_yaxes(
        title="Revenue (₹)",
        tickprefix="₹",
        separatethousands=True,
    )

    fig.update_xaxes(
        title="Hour of Day",
    )

    return _style_chart(fig)
