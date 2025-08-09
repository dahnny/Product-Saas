from fastapi import Depends, status, HTTPException, APIRouter
from typing import List
from sqlalchemy.orm import Session
from app.db.crud.order import create_customer, create_order, get_customer_by_email, get_order_by_id, get_all_orders
from app.db.crud.product import get_product_by_id
from app.db.models.order_models.order_item import OrderItem
from app.db.schemas.order_schemas.customer import CustomerCreate
from app.db.schemas.order_schemas.order import CheckoutCreate, OrderCreate, OrderResponse
from app.api.deps import get_db, get_current_user, get_tenant_context
from app.core.tenant_context import TenantContext
from app.db.models.order_models.order import Order
from app.db.models.tenant_user import TenantRole

router = APIRouter(prefix="/orders", tags=["orders"])

@router.get("/", response_model=List[OrderResponse], status_code=status.HTTP_200_OK)
def read_all_orders(
    skip: int = 0, limit: int = 100,
    db: Session = Depends(get_db),
    tenant: TenantContext = Depends(get_tenant_context)
):
    if tenant.role not in [TenantRole.OWNER, TenantRole.MANAGER]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not enough permissions")
    orders = get_all_orders(db, tenant.tenant_id, skip=skip, limit=limit)
    return orders

@router.post("/checkout", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def checkout(data: CheckoutCreate, 
             db: Session = Depends(get_db), 
             tenant: TenantContext = Depends(get_tenant_context)):
    customer = get_customer_by_email(db, data.email, tenant.tenant_id)
    if not customer:
        customer = create_customer(db, CustomerCreate(
            email=data.email,
            name=data.full_name,
            phone_number=data.phone_number,
            address=data.address
        ), tenant.tenant_id)
        
    total_amount = 0
    order_items = []
    for item in data.order_items:
        product = get_product_by_id(db, item.product_id, tenant.tenant_id)
        if not product:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        total_amount += product.price * item.quantity
        order_items.append({
            "product_id": item.product_id,
            "quantity": item.quantity,
            "unit_price": product.price
        })
    order_data = OrderCreate(
        customer_id=customer.id,
        total_amount=total_amount,
        status="PENDING",
    )
    order = create_order(db, order_data, tenant.tenant_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Order creation failed")
    for item in order_items:
        db.add(OrderItem(
            order_id=order.id,
            quantity=item['quantity'],
            product_id=item['product_id'],
            unit_price=item['unit_price']
        ))
    db.commit()
    return order

@router.get("/{order_id}", response_model=OrderResponse, 
            status_code=status.HTTP_200_OK)
def read_order(order_id: int, 
               db: Session = Depends(get_db), 
               tenant: TenantContext = Depends(get_tenant_context)):
    order = get_order_by_id(db, order_id, tenant.tenant_id)
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Order not found")
    return order