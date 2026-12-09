
import streamlit as st


def render_comparison_cards(comparison):

    current = comparison["current"]
    previous = comparison["previous"]

    def format_change(value):

        if value is None:
            return "N/A (no previous data)"

        arrow = "↑" if value > 0 else "↓" if value < 0 else "→"

        return f"{arrow} {abs(value):.2f}%"

    st.subheader("Sales Performance vs Previous Period")

    metrics = [
        (
            "Revenue",
            current["revenue"],
            previous["revenue"],
            comparison["revenue_change"],
            "₹",
        ),
        (
            "Orders",
            current["orders"],
            previous["orders"],
            comparison["orders_change"],
            "",
        ),
        (
            "Units Sold",
            current["units"],
            previous["units"],
            comparison["units_change"],
            "",
        ),
        (
            "Average Order Value",
            current["aov"],
            previous["aov"],
            comparison["aov_change"],
            "₹",
        ),
    ]

    columns = st.columns(4)

    for column, metric in zip(columns, metrics):

        title, current_value, previous_value, change, prefix = metric

        with column:

            if prefix == "₹":
                current_display = f"₹{current_value:,.2f}"
                previous_display = f"₹{previous_value:,.2f}"
            else:
                current_display = f"{current_value:,.0f}"
                previous_display = f"{previous_value:,.0f}"

            st.metric(
                label=title,
                value=current_display,
                delta=format_change(change),
            )

            st.caption(
                f"Previous period: {previous_display}"
            )

    st.info(
        f"Revenue difference: ₹"
        f"{comparison['revenue_difference']:,.2f}"
    )
