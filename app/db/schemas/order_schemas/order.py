from pydantic import BaseModel, Field
from datetime import datetime
from typing import List


class OrderItemCreate(BaseModel):   
    product_id: int
    quantity: int = Field(..., ge=1, description="Quantity must be at least 1")
    
class CheckoutCreate(BaseModel):
    full_name: str
    email: str
    phone_number: str | None = None
    address: str | None = None
    order_items: List[OrderItemCreate]
    
class OrderCreate(BaseModel):
    customer_id: int
    total_amount: float
    status: str = "PENDING"
    
class OrderResponse(BaseModel):
    id: int
    tenant_id: int
    customer_id: int
    total_amount: float
    created_at: datetime
    status: str
    order_items: List[OrderItemCreate]
    
    class Config:
        orm_mode = True
        use_enum_values = True