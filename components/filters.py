
import streamlit as st

from services.sales_service import get_filter_options


def render_filters():

    options = get_filter_options()

    st.sidebar.title("Sales Filters")

    st.sidebar.caption(
        "Customize your bakery sales analysis"
    )

    # ------------------------------------------
    # DATE FILTER
    # ------------------------------------------

    st.sidebar.subheader("Date Range")

    start_date = st.sidebar.date_input(
        "Start Date",
        value=options["min_date"],
        min_value=options["min_date"],
        max_value=options["max_date"],
        key="start_date",
    )

    end_date = st.sidebar.date_input(
        "End Date",
        value=options["max_date"],
        min_value=options["min_date"],
        max_value=options["max_date"],
        key="end_date",
    )

    if start_date > end_date:
        st.sidebar.error(
            "Start date cannot be after end date."
        )
        return None

    # ------------------------------------------
    # CATEGORY FILTER
    # ------------------------------------------

    st.sidebar.subheader("Product Filters")

    categories = ["All Categories"] + options["categories"]

    selected_category = st.sidebar.selectbox(
        "Select Category",
        categories,
    )

    # ------------------------------------------
    # PRODUCT FILTER
    # ------------------------------------------

    product_options = options["products"]

    if selected_category != "All Categories":

        product_options = [
            p for p in product_options
            if any(
                p["name"] == row["product_name"]
                for row in []
            )
        ]

        # Obtain the category mapping from the database.
        from database.db import SessionLocal
        from database.models import Product

        session = SessionLocal()

        try:
            product_options = [
                {"id": p.product_id, "name": p.product_name}
                for p in session.query(Product)
                .filter(Product.category == selected_category)
                .order_by(Product.product_name)
                .all()
            ]
        finally:
            session.close()

    product_choices = {
        "All Products": None
    }

    product_choices.update({
        p["name"]: p["id"]
        for p in product_options
    })

    selected_product = st.sidebar.selectbox(
        "Select Product",
        list(product_choices.keys()),
    )

    selected_product_id = product_choices[selected_product]

    # ------------------------------------------
    # RESET / FILTER SUMMARY
    # ------------------------------------------

    st.sidebar.divider()

    st.sidebar.caption(
        f"Selected category: {selected_category}"
    )

    st.sidebar.caption(
        f"Selected product: {selected_product}"
    )

    return {
        "start_date": start_date,
        "end_date": end_date,
        "category": (
            None
            if selected_category == "All Categories"
            else selected_category
        ),
        "product_id": selected_product_id,
    }
