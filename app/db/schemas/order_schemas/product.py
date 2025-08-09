from pydantic import BaseModel
from datetime import datetime


class ProductBase(BaseModel):
    name: str
    description: str | None = None
    price: float
    quantity_in_stock: int = 0
    is_available: bool = True
    
class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    price: float | None = None
    quantity_in_stock: int | None = None
    is_available: bool | None = None
    
class ProductResponse(ProductBase):
    id: int
    tenant_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
        use_enum_values = True