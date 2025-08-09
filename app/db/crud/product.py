from sqlalchemy.orm import Session
from app.db.models.order_models.product import Product
from app.db.schemas.order_schemas.product import ProductCreate, ProductUpdate


def get_product_by_id(db: Session, product_id: int, tenant_id: int) -> Product | None:
    """
    Retrieve a product by its ID.
    """
    return db.query(Product).filter(Product.id == product_id, 
                                    Product.tenant_id == tenant_id).first()

def get_all_products(db: Session, tenant_id: int, skip: int = 0, limit: int = 100) -> list[Product]:
    """
    Retrieve all products for a specific tenant.
    """
    return db.query(Product).filter(Product.tenant_id == tenant_id).offset(skip).limit(limit).all()

def create_product(db: Session, 
                   product: ProductCreate, 
                   tenant_id: int) -> Product:
    """
    Create a new product in the database.
    """    
    db_product = Product(
        tenant_id=tenant_id,
        name=product.name,
        description=product.description,
        price=product.price,
        quantity_in_stock=product.quantity_in_stock,
        is_available=product.is_available,
    )
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

def update_product(db: Session, 
                   product_id: int,
                   tenant_id: int, 
                   product_update: ProductUpdate) -> Product | None:
    """
    Update an existing product.
    """
    db_product = get_product_by_id(db, product_id, tenant_id)
    if not db_product:
        return None

    for key, value in product_update.dict(exclude_unset=True).items():
        setattr(db_product, key, value)

    db.commit()
    db.refresh(db_product)
    return db_product


def delete_product(db: Session, product_id: int, tenant_id: int) -> bool:
    """
    Delete a product by its ID.
    """
    db_product = get_product_by_id(db, product_id, tenant_id)
    if not db_product:
        return False
    db.delete(db_product)
    db.commit()
    return True
