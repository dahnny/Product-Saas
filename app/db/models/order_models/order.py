from sqlalchemy import Column, Integer, String, ForeignKey, TIMESTAMP, text, Boolean
from app.db.models.base import Base
from sqlalchemy.orm import relationship
from enum import Enum
from sqlalchemy import Enum as SQLEnum

class OrderStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), 
                       nullable=False, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id", ondelete="CASCADE"), 
                         nullable=False, index=True)
    total_amount = Column(Integer, nullable=False)
    
    created_at = Column(TIMESTAMP(timezone=True), server_default=text('now()'), nullable=False)
    status = Column(SQLEnum(OrderStatus, name="orderstatus", create_type=False),
                    default=OrderStatus.PENDING.value, nullable=False)
    
    customers = relationship("Customer", back_populates="orders", passive_deletes=True)
    tenants = relationship("Tenant", back_populates="orders", passive_deletes=True)
    order_items = relationship("OrderItem", back_populates="orders", passive_deletes=True)