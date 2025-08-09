from sqlalchemy.orm import Session
from app.db.models.order_models.customer import Customer
from app.db.models.order_models.order import Order
from app.db.schemas.order_schemas.customer import CustomerCreate
from app.db.crud.tenant import get_acting_tenant_user
from app.db.schemas.order_schemas.order import OrderCreate


def create_customer(db: Session,
                   customer: CustomerCreate,
                   tenant_id: int) -> Customer:
    """
    Create a new customer in the database.
    """
    db_customer = Customer(**customer.dict(), tenant_id=tenant_id)
    db.add(db_customer)
    db.flush()
    return db_customer


def get_customer_by_email(db: Session, email: str, tenant_id: int) -> Customer | None:
    """
    Retrieve a customer by their email.
    """
    return db.query(Customer).filter(
        Customer.email == email,
        Customer.tenant_id == tenant_id
    ).first()
    

def create_order(db: Session, order: OrderCreate, tenant_id: int) -> Order:
    """
    Create a new order in the database.
    """
    db_order = Order(
                        customer_id=order.customer_id,
                        total_amount=order.total_amount,
                        status=order.status,
                        tenant_id=tenant_id)
    db.add(db_order)
    db.flush()
    db.refresh(db_order)
    return db_order

def get_order_by_id(db: Session, order_id: int, tenant_id: int) -> Order | None:
    """
    Retrieve an order by its ID.
    """
    return db.query(Order).filter(
        Order.id == order_id,
        Order.tenant_id == tenant_id
    ).first()
    
def get_all_orders(db: Session, tenant_id: int, skip: int = 0, limit: int = 100) -> list[Order]:
    """
    Retrieve all orders for a specific tenant.
    """
    return db.query(Order).filter(Order.tenant_id == tenant_id).offset(skip).limit(limit).all()