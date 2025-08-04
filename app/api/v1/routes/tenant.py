from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from app.core.tenant_context import TenantContext
from app.db.crud.tenant import (create_tenant,
                                get_acting_tenant_user,
                                get_tenant, update_tenant,
                                update_tenant_role as update_tenant_user_role,
                                delete_tenant)
from app.db.models.tenant_user import TenantRole
from app.db.schemas.tenant import TenantCreate, TenantResponse, TenantRoleUpdate, TenantUpdate
from app.db.models import User
from app.api.deps import get_db, get_current_user, get_tenant_context
from app.db.schemas.tenant import TenantUserResponse



router = APIRouter(prefix="/tenants", tags=["tenants"])


@router.post("/", response_model=TenantResponse, status_code=status.HTTP_201_CREATED)
def create_tenant_fxn(
    tenant: TenantCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_tenant = create_tenant(db, tenant, current_user.id)
    if not new_tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Failed to create tenant")
    return new_tenant

@router.get("/{tenant_id}", response_model=TenantResponse)
def get_tenant_fxn(
    tenant_id: int,
    db: Session = Depends(get_db)
):
    tenant = get_tenant(db, tenant_id)
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    return tenant

@router.put("/{tenant_id}", response_model=TenantResponse, status_code=status.HTTP_200_OK)
def update_tenant_fxn(
    tenant_id: int,
    tenant_update: TenantUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    existing_tenant = get_tenant(db, tenant_id)
    if not existing_tenant or existing_tenant.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    updated_tenant = update_tenant(db, tenant_id, tenant_update)
    if not updated_tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    return updated_tenant

@router.put("/{tenant_id}/users/{user_id}/role", response_model=TenantUserResponse)
def update_tenant_user_role_fxn(
    tenant_id: int,
    user_id: int,
    role_data: TenantRoleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    acting_user = get_acting_tenant_user(db, tenant_id, current_user.id)
    if not acting_user or acting_user.role not in [TenantRole.OWNER, TenantRole.MANAGER]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Not authorized to update user role")
    if role_data.role == TenantRole.OWNER and acting_user.role != TenantRole.OWNER:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Only owners can assign owner role")

    updated_tenant_user = update_tenant_user_role(db, tenant_id, user_id, role_data.role, current_user.id)
    if not updated_tenant_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Tenant user not found")
    return updated_tenant_user

@router.delete("/{tenant_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tenant_fxn(
    tenant_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    acting_user = get_acting_tenant_user(db, tenant_id, current_user.id)
    if not acting_user or acting_user.role != TenantRole.OWNER:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Not authorized to delete tenant")

    deleted = delete_tenant(db, tenant_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Tenant not found")
        



