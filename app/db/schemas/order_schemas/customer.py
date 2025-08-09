from pydantic import BaseModel, Field
from typing import List


class CustomerCreate(BaseModel):
    name: str
    email: str
    phone_number: str | None = None


class CustomerResponse(BaseModel):
    id: int
    full_name: str
    email: str
    phone_number: str | None = None
    created_at: str

    class Config:
        orm_mode = True