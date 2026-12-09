
import pandas as pd

from sqlalchemy import func

from database.db import (
    Base,
    engine,
    SessionLocal,
)

from database.models import (
    Product,
    Order,
    OrderItem,
)


# ==================================================
# CONFIGURATION
# ==================================================

CSV_FILE = "data/raw/bakery_sales.csv"


# ==================================================
# LOAD CSV DATA
# ==================================================

print("Loading bakery sales dataset...")

df = pd.read_csv(
    CSV_FILE,
    parse_dates=["transaction_date"],
)

print(f"Loaded {len(df):,} transaction records.")


# ==================================================
# CREATE DATABASE TABLES
# ==================================================

print("Creating database tables...")

Base.metadata.create_all(
    bind=engine,
)

print("Database tables created successfully.")


# ==================================================
# INSERT DATA
# ==================================================

session = SessionLocal()

try:

    # --------------------------------------------------
    # INSERT PRODUCTS
    # --------------------------------------------------

    print("Inserting products...")

    products_df = (
        df[
            [
                "product_id",
                "product_name",
                "category",
                "unit_price",
            ]
        ]
        .drop_duplicates(subset=["product_id"])
    )

    products = [
        Product(
            product_id=row.product_id,
            product_name=row.product_name,
            category=row.category,
            unit_price=float(row.unit_price),
        )
        for row in products_df.itertuples(index=False)
    ]

    session.add_all(products)

    session.flush()

    print(f"Products inserted: {len(products):,}")


    # --------------------------------------------------
    # INSERT ORDERS
    # --------------------------------------------------

    print("Inserting orders...")

    orders_df = (
        df[
            [
                "order_id",
                "transaction_date",
            ]
        ]
        .drop_duplicates(subset=["order_id"])
    )

    orders = [
        Order(
            order_id=row.order_id,
            transaction_date=row.transaction_date.to_pydatetime(),
        )
        for row in orders_df.itertuples(index=False)
    ]

    session.add_all(orders)

    session.flush()

    print(f"Orders inserted: {len(orders):,}")


    # --------------------------------------------------
    # INSERT ORDER ITEMS
    # --------------------------------------------------

    print("Inserting order items...")

    order_items = [
        OrderItem(
            transaction_id=int(row.transaction_id),
            order_id=row.order_id,
            product_id=row.product_id,
            quantity=int(row.quantity),
            unit_price=float(row.unit_price),
            discount=float(row.discount),
            revenue=float(row.revenue),
        )
        for row in df.itertuples(index=False)
    ]

    session.add_all(order_items)

    session.flush()

    print(
        f"Order items inserted: "
        f"{len(order_items):,}"
    )


    # --------------------------------------------------
    # COMMIT TRANSACTION
    # --------------------------------------------------

    session.commit()

    print("\nDatabase initialized successfully!")


except Exception as error:

    session.rollback()

    print("Database initialization failed.")

    print(error)

    raise


finally:

    session.close()


# ==================================================
# VALIDATE DATABASE
# ==================================================

session = SessionLocal()

try:

    product_count = (
        session.query(func.count(Product.product_id))
        .scalar()
    )

    order_count = (
        session.query(func.count(Order.order_id))
        .scalar()
    )

    item_count = (
        session.query(func.count(OrderItem.transaction_id))
        .scalar()
    )

    total_revenue = (
        session.query(func.sum(OrderItem.revenue))
        .scalar()
    )

    print("\nDATABASE SUMMARY")

    print("------------------------------")

    print(f"Products: {product_count:,}")

    print(f"Orders: {order_count:,}")

    print(f"Order items: {item_count:,}")

    print(f"Total revenue: ₹{total_revenue:,.2f}")

    assert product_count == df["product_id"].nunique()

    assert order_count == df["order_id"].nunique()

    assert item_count == len(df)

    print("\nAll database validation checks passed!")


finally:

    session.close()
