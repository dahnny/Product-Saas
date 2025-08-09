from sqlalchemy import Column, Integer, String, ForeignKey, TIMESTAMP, text, Boolean
from app.db.models.base import Base
from sqlalchemy.orm import relationship

"""This file defines the OrderItem model for the tenant's order items in the database.
It includes relationships to the Order and Product models, allowing for easy access to
the associated order and product details.
"""
class OrderItem(Base):
    __tablename__ = "order_items"
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), 
                      nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), 
                        nullable=False, index=True)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Integer, nullable=False)
    created_at = Column(TIMESTAMP(timezone=True), server_default=text('now()'), nullable=False)
    
    orders = relationship("Order", back_populates="order_items", passive_deletes=True)
    products = relationship("Product", back_populates="order_items", passive_deletes=True)