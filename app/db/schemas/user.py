from enum import Enum
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime


class UserBase(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    
class UserCreate(UserBase):
    phone_number: str | None = None
    
class UserResponse(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime  # ISO format date string
    phone_number: str | None = None
    token_version: int | None = None

    class Config:
        orm_mode = True  # This allows Pydantic to read data from ORM models
        
class UserLogin(BaseModel):
    email: EmailStr
    password: str
    
    class Config:
        orm_mode = True
        
class UserUpdate(BaseModel):
    email: EmailStr | None = None
    password: str | None = None
    phone_number: str | None = None
    
class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"
    
class UserRoleUpdate(BaseModel):
    role: UserRole
    
class ChangePassword(BaseModel):
    old_password: str 
    new_password: str = Field(min_length=8, max_length=128)
    

