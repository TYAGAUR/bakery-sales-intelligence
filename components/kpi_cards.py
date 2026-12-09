
import streamlit as st


def render_kpi_cards(kpis):

    st.subheader("Business Performance")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="Total Revenue",
            value=f"₹{kpis['total_revenue']:,.0f}",
        )

    with col2:
        st.metric(
            label="Total Orders",
            value=f"{kpis['total_orders']:,}",
        )

    with col3:
        st.metric(
            label="Average Order Value",
            value=f"₹{kpis['average_order_value']:,.2f}",
        )

    with col4:
        st.metric(
            label="Units Sold",
            value=f"{kpis['total_units']:,}",
        )

    # Additional metrics

    col5, col6 = st.columns(2)

    with col5:
        st.metric(
            label="Average Selling Price",
            value=f"₹{kpis['average_selling_price']:,.2f}",
        )

    with col6:
        st.metric(
            label="Items Per Order",
            value=f"{kpis['average_items_per_order']:.2f}",
        )
