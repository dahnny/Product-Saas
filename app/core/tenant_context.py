# app/core/tenant_context.py
from pydantic import BaseModel
from app.db.models.tenant_user import TenantRole

class TenantContext(BaseModel):
    tenant_id: int
    user_id: int
    role: TenantRole
