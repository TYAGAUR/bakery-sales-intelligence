
from sqlalchemy import (
    Column,
    String,
    Integer,
    Float,
    DateTime,
    ForeignKey,
)

from sqlalchemy.orm import relationship

from database.db import Base


# ==================================================
# PRODUCTS TABLE
# ==================================================

class Product(Base):

    __tablename__ = "products"

    product_id = Column(
        String(10),
        primary_key=True,
    )

    product_name = Column(
        String(100),
        nullable=False,
    )

    category = Column(
        String(50),
        nullable=False,
    )

    unit_price = Column(
        Float,
        nullable=False,
    )

    # One product can appear in many order items.
    order_items = relationship(
        "OrderItem",
        back_populates="product",
    )


# ==================================================
# ORDERS TABLE
# ==================================================

class Order(Base):

    __tablename__ = "orders"

    order_id = Column(
        String(20),
        primary_key=True,
    )

    transaction_date = Column(
        DateTime,
        nullable=False,
        index=True,
    )

    # One order can contain many order items.
    order_items = relationship(
        "OrderItem",
        back_populates="order",
    )


# ==================================================
# ORDER ITEMS TABLE
# ==================================================

class OrderItem(Base):

    __tablename__ = "order_items"

    transaction_id = Column(
        Integer,
        primary_key=True,
    )

    order_id = Column(
        String(20),
        ForeignKey("orders.order_id"),
        nullable=False,
        index=True,
    )

    product_id = Column(
        String(10),
        ForeignKey("products.product_id"),
        nullable=False,
        index=True,
    )

    quantity = Column(
        Integer,
        nullable=False,
    )

    unit_price = Column(
        Float,
        nullable=False,
    )

    discount = Column(
        Float,
        nullable=False,
        default=0.0,
    )

    revenue = Column(
        Float,
        nullable=False,
    )

    # Relationships
    order = relationship(
        "Order",
        back_populates="order_items",
    )

    product = relationship(
        "Product",
        back_populates="order_items",
    )
