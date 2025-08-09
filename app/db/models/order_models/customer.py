from sqlalchemy import Column, Integer, String, ForeignKey, TIMESTAMP, text, Boolean
from app.db.models.base import Base
from sqlalchemy.orm import relationship

class Customer(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"),
                       nullable=False, index=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    phone_number = Column(String, nullable=True)
    created_at = Column(TIMESTAMP(timezone=True), server_default=text('now()'), 
                        nullable=False)

    orders = relationship("Order", back_populates="customers", passive_deletes=True)
    tenants = relationship("Tenant", back_populates="customers", passive_deletes=True)