from fastapi import APIRouter, Depends, HTTPException,status
from sqlalchemy.orm import Session
from app.db.crud.product import create_product, get_all_products, get_product_by_id, update_product, delete_product
from app.db.schemas.order_schemas.product import ProductCreate, ProductUpdate, ProductResponse
from typing import List
from app.api.deps import get_db, get_current_user, get_tenant_context
from app.core.tenant_context import TenantContext
from app.db.models.order_models.product import Product
from app.db.models.tenant_user import TenantUser
from app.db.models.tenant_user import TenantRole
router = APIRouter()

@router.post("/products/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_new_product_fxn(product: ProductCreate, db: Session = Depends(get_db), 
                       tenant: TenantContext = Depends(get_tenant_context)) -> ProductResponse:
    
    if tenant.role not in [TenantRole.OWNER, TenantRole.STAFF, TenantRole.MANAGER]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="You do not have permission to create products")
    db_product = create_product(db, product, tenant.tenant_id)
    if not db_product:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Product already exists")
    return db_product

@router.get("/products/{product_id}", response_model=ProductResponse)
def read_product_fxn(product_id: int, db: Session = Depends(get_db),                 
                 tenant: TenantContext = Depends(get_tenant_context)) -> ProductResponse:
    db_product = get_product_by_id(db, product_id, tenant.tenant_id)
    if not db_product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Product not found")
    return db_product

@router.get("/products/", response_model=List[ProductResponse])
def read_all_products_fxn(skip: int = 0, limit: int = 100,
                          db: Session = Depends(get_db),                 
                          tenant: TenantContext = Depends(get_tenant_context)) -> List[ProductResponse]:
    db_products = get_all_products(db, tenant.tenant_id, skip=skip, limit=limit)
    if not db_products:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="No products found")
    return db_products


@router.put("/products/{product_id}", response_model=ProductResponse)
def update_product_fxn(product_id: int, product: ProductUpdate, db: Session = Depends(get_db), 
                   tenant: TenantContext = Depends(get_tenant_context)) -> ProductResponse:

    if tenant.role not in [TenantRole.OWNER, TenantRole.STAFF, TenantRole.MANAGER]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="You do not have permission to update products")
    updated_product = update_product(db, product_id, tenant.tenant_id, product)
    if not updated_product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Product not found")
    return updated_product

@router.delete("/products/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product_fxn(product_id: int, db: Session = Depends(get_db),
                   tenant: TenantContext = Depends(get_tenant_context)) -> None:
    if tenant.role not in [TenantRole.OWNER, TenantRole.STAFF, TenantRole.MANAGER]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="You do not have permission to delete products")
    success = delete_product(db, product_id, tenant.tenant_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Product not found")
