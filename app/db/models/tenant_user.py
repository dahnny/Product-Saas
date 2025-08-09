from sqlalchemy import Column, Integer, ForeignKey, TIMESTAMP, text, String
from app.db.models.base import Base
from sqlalchemy.orm import relationship
from enum import Enum
from sqlalchemy import Enum as SQLEnum

class TenantRole(str, Enum):
    OWNER = "owner"
    MANAGER = "manager"
    STAFF = "staff"
    
    @classmethod
    def _missing_(cls, value):
        if isinstance(value, str):
            value = value.lower()
            for member in cls:
                if member.value == value:
                    return member
        raise ValueError(f"{value} is not a valid {cls.__name__}")

class TenantUser(Base):
    __tablename__ = "tenant_users"
    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(TIMESTAMP(timezone=True), server_default=text('now()'), nullable=False)
    role = Column(SQLEnum(TenantRole, name="tenantrole", create_type=False), 
                  default=TenantRole.STAFF.value,
                  nullable=False)

    tenants = relationship("Tenant", back_populates="tenant_users", passive_deletes=True)
    users = relationship("User", back_populates="tenant_users")