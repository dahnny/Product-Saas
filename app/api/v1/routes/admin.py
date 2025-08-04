from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.api.deps import get_db, admin_required
from app.db.crud.user import get_user
from app.db.models.user import User
from app.db.schemas.user import UserResponse, UserRoleUpdate

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/users", response_model=List[UserResponse])
def list_all_users(
    db: Session = Depends(get_db),
    _: User = Depends(admin_required)
):
    return db.query(User).all()

# change role of a user
@router.patch("/users/{user_id}/role", 
               response_model=UserResponse)
def change_user_role(
    user_id: int,
    data: UserRoleUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(admin_required)
):
    user = get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.role == data.role:
        raise HTTPException(status_code=400,
                            detail="User already has this role")
    user.role = data.role
    db.commit()
    db.refresh(user)
    return user

@router.delete("/users/{user_id}",
               status_code=204)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(admin_required)
):
    user = get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()
    
    return {"detail": "User deleted successfully"}

@router.get("/users/{user_id}", response_model=UserResponse)
def toggle_user_activation(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(admin_required)
):
    user = get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_active = not user.is_active
    db.commit()
    db.refresh(user)
    return user
