from sqlalchemy import Column, Integer, String, TIMESTAMP, text, Boolean
from app.db.models.base import Base
from sqlalchemy.orm import relationship



class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    password = Column(String, nullable=False)
    created_at = Column(TIMESTAMP(timezone=True), server_default=text('now()'), nullable=False)
    phone_number = Column(String, nullable=True)
    token_version = Column(Integer, default=0)
    
    tenant_users = relationship("TenantUser", back_populates="users")
