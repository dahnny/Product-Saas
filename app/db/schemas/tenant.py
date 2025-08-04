from pydantic import BaseModel, Field
from datetime import datetime

from app.db.models.tenant_user import TenantRole

class TenantBase(BaseModel):
    name: str
    is_active: bool

class TenantCreate(TenantBase):
    pass

class TenantResponse(TenantBase):
    id: int
    user_id: int
    created_at: datetime

    class Config:
        orm_mode = True
        
class TenantUpdate(BaseModel):
    name: str | None = None
    is_active: bool | None = None
    
    class Config:
        orm_mode = True
        use_enum_values = True
        
class TenantRoleUpdate(BaseModel):
    role: TenantRole
    
    class Config:
        orm_mode = True
        use_enum_values = True

class TenantUserResponse(BaseModel):
    tenant_id: int
    user_id: int
    role: TenantRole
    
    class Config:
        orm_mode = True
        use_enum_values = True