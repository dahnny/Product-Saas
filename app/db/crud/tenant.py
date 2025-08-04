from sqlalchemy.orm import Session
from app.db.models.tenant import Tenant
from app.db.models.tenant_user import TenantRole, TenantUser
from app.db.models.user import User
from app.db.schemas.tenant import TenantCreate, TenantResponse, TenantUpdate



def create_tenant(db: Session, tenant: TenantCreate, user_id: int) -> TenantResponse:
    db_tenant = Tenant(
        name=tenant.name,
        is_active=tenant.is_active,
        user_id=user_id
    )
    existing_tenant = db.query(Tenant).filter(Tenant.name == tenant.name).first()
    if existing_tenant:
        return None
    db.add(db_tenant)
    db.commit()
    db.refresh(db_tenant)
    
    # get the tenant id
    if not db_tenant.id:
        return None

    # create the tenant user with OWNER role
    tenant_user = TenantUser(tenant_id=db_tenant.id, user_id=user_id, role=TenantRole.OWNER.value)
    db.add(tenant_user)
    db.commit()
    db.refresh(tenant_user)

    return db_tenant

def get_tenant(db: Session, tenant_id: int) -> TenantResponse:
    return db.query(Tenant).filter(Tenant.id == tenant_id).first()

def update_tenant(db: Session, tenant_id: int,
                  tenant_update: TenantUpdate) -> TenantResponse:
    db_tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not db_tenant:
        return None
    update_data = tenant_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_tenant, key, value)
    db.commit()
    db.refresh(db_tenant)
    return db_tenant

def get_acting_tenant_user(db: Session, tenant_id: int, user_id: int) -> TenantUser:
    return db.query(TenantUser).filter(
        TenantUser.tenant_id == tenant_id,
        TenantUser.user_id == user_id
    ).first()

def update_tenant_role(db: Session, tenant_id: int,
                       user_id: int, role: TenantRole, 
                       acting_user_id: int) -> TenantUser:
    tenant_user = db.query(TenantUser).filter(
        TenantUser.tenant_id == tenant_id,
        TenantUser.user_id == user_id
    ).first()
    if not tenant_user:
        return None
    tenant_user.role = role
    db.commit()
    db.refresh(tenant_user)
    return tenant_user

def delete_tenant(db: Session, tenant_id: int) -> bool:
    db_tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not db_tenant:
        return False
    db.delete(db_tenant)
    db.commit()
    return True
