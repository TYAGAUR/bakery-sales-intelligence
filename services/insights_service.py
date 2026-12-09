
# ==================================================
# AUTOMATED BUSINESS INSIGHTS
# ==================================================

def generate_business_insights(
    daily,
    category,
    product_performance,
    weekday_weekend,
    hourly,
    slow_moving,
):

    insights = []

    # ------------------------------------------------
    # 1. TOP REVENUE-GENERATING PRODUCT
    # ------------------------------------------------

    if not product_performance.empty:

        top_product = product_performance.sort_values(
            "revenue",
            ascending=False,
        ).iloc[0]

        insights.append({
            "title": "Top Revenue Product",
            "message": (
                f"{top_product['product_name']} generated "
                f"₹{top_product['revenue']:,.2f} in revenue."
            ),
            "type": "success",
        })

    # ------------------------------------------------
    # 2. BEST-PERFORMING CATEGORY
    # ------------------------------------------------

    if not category.empty:

        top_category = category.sort_values(
            "revenue",
            ascending=False,
        ).iloc[0]

        insights.append({
            "title": "Best Performing Category",
            "message": (
                f"{top_category['category']} is the leading "
                f"category, generating "
                f"₹{top_category['revenue']:,.2f}."
            ),
            "type": "success",
        })

    # ------------------------------------------------
    # 3. HIGHEST REVENUE DAY
    # ------------------------------------------------

    if not daily.empty:

        best_day = daily.loc[
            daily["revenue"].idxmax()
        ]

        insights.append({
            "title": "Highest Revenue Day",
            "message": (
                f"{best_day['date']} recorded the highest "
                f"daily revenue of ₹{best_day['revenue']:,.2f}."
            ),
            "type": "info",
        })

    # ------------------------------------------------
    # 4. WEEKDAY VS WEEKEND
    # ------------------------------------------------

    if not weekday_weekend.empty:

        weekday = weekday_weekend[
            weekday_weekend["day_type"] == "Weekday"
        ]

        weekend = weekday_weekend[
            weekday_weekend["day_type"] == "Weekend"
        ]

        if not weekday.empty and not weekend.empty:

            weekday_revenue = weekday.iloc[0]["revenue"]
            weekend_revenue = weekend.iloc[0]["revenue"]

            if weekend_revenue > weekday_revenue:
                message = (
                    "Weekend revenue is higher than weekday revenue. "
                    "Consider increasing weekend inventory and staffing."
                )
            elif weekday_revenue > weekend_revenue:
                message = (
                    "Weekday revenue is higher than weekend revenue. "
                    "Consider weekday promotions and customer retention offers."
                )
            else:
                message = (
                    "Weekday and weekend revenue are approximately equal."
                )

            insights.append({
                "title": "Weekday vs Weekend",
                "message": message,
                "type": "info",
            })

    # ------------------------------------------------
    # 5. PEAK SALES HOUR
    # ------------------------------------------------

    if not hourly.empty:

        peak_hour = hourly.loc[
            hourly["revenue"].idxmax()
        ]

        hour = int(peak_hour["hour"])

        insights.append({
            "title": "Peak Sales Hour",
            "message": (
                f"The highest sales activity occurred around "
                f"{hour:02d}:00, with revenue of "
                f"₹{peak_hour['revenue']:,.2f}."
            ),
            "type": "info",
        })

    # ------------------------------------------------
    # 6. SLOW-MOVING PRODUCTS
    # ------------------------------------------------

    if not slow_moving.empty:

        product_names = ", ".join(
            slow_moving["product_name"].head(3).tolist()
        )

        insights.append({
            "title": "Inventory Attention Required",
            "message": (
                f"Consider reviewing these slow-moving products: "
                f"{product_names}."
            ),
            "type": "warning",
        })

    return insights
