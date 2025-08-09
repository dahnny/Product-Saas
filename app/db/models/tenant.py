from sqlalchemy import Column, Integer, String, TIMESTAMP, text, ForeignKey, Boolean
from app.db.models.base import Base
from sqlalchemy.orm import relationship

class Tenant(Base):
    __tablename__ = "tenants"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer,
                     ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name = Column(String,
                  unique=True, index=True, nullable=False)
    created_at = Column(TIMESTAMP(timezone=True),
                        server_default=text('now()'),
                        nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    
    tenant_users = relationship("TenantUser",
                                back_populates="tenants",
                                passive_deletes=True)    
    products = relationship("Product",
                            back_populates="tenants",
                            passive_deletes=True)
    orders = relationship("Order",
                          back_populates="tenants",
                          passive_deletes=True)
    customers = relationship("Customer",
                             back_populates="tenants",
                             passive_deletes=True)