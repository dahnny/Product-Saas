from sqlalchemy import Column, Integer, String, ForeignKey, TIMESTAMP, text, Boolean
from app.db.models.base import Base
from sqlalchemy.orm import relationship

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(String, nullable=True)
    price = Column(Integer, nullable=False)
    quantity_in_stock = Column(Integer, default=0, nullable=False)
    is_available = Column(Boolean, default=True, nullable=False)
    created_at = Column(TIMESTAMP(timezone=True), server_default=text('now()'), nullable=False)
    updated_at = Column(TIMESTAMP(timezone=True), server_default=text('now()'),
                        onupdate=text('now()'), nullable=False)
    
    tenant = relationship("Tenant", back_populates="products", passive_deletes=True)
    order_items = relationship("OrderItem", back_populates="product", passive_deletes=True)