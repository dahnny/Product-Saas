from app.api.deps import get_db
from app.db.models.user import User
from app.db.crud.user import create_user, get_user, get_user_by_email, update_user as update_user_db
from app.db.schemas.user import UserCreate, UserResponse, UserUpdate
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.utils.utils import change_password as change_user_password
from app.api.deps import get_current_user
from app.db.schemas.user import ChangePassword 
from app.tasks.email import send_password_change_confirmation, send_welcome_email
from app.exceptions.http_exceptions import (
    UserNotFoundException,
    UserAlreadyExistsException,
    UserNotAuthenticatedException,
    UserUpdateFailedException
)

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_new_user(
    user: UserCreate,
    db: Session = Depends(get_db)
) -> UserResponse:
    existing_user = get_user_by_email(db, user.email)
    if existing_user:
        raise UserAlreadyExistsException()
    new_user = create_user(db, user)
    
    # Send welcome email asynchronously
    send_welcome_email.delay(new_user.email, new_user.email.split('@')[0])
    
    return new_user

@router.get("/{user_id}", response_model=UserResponse)
def read_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    user = get_user(db, user_id)
    if not user:
        raise UserNotFoundException()
    if not current_user:
        raise UserNotAuthenticatedException()
    return user

@router.put("/{user_id}", response_model=UserResponse, status_code=status.HTTP_200_OK)
def update_user(
    user_id: int,
    user: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
    
) -> UserResponse:
    existing_user = get_user(db, user_id)
    if not existing_user:
        raise UserNotFoundException()
    if not current_user:
        raise UserNotAuthenticatedException()
    
    updated_user = update_user_db(db, user_id, user)
    if not updated_user:
        raise UserUpdateFailedException()
    return updated_user

@router.post("/change-password", status_code=status.HTTP_200_OK)
def change_password(
    payload: ChangePassword,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not current_user:
        raise UserNotAuthenticatedException()
    change_user_password(db, current_user, payload)
    
    # Send password change confirmation email asynchronously
    send_password_change_confirmation.delay(current_user.email, current_user.email.split('@')[0])
    
    return {"message": "Password Updated Successfully"}

# @router.get("/", response_model=List[UserResponse])
# def read_users(
#     db: Session = Depends(get_db)
# ) -> List[UserResponse]:
#     users = db.query(User).all()
#     if not users:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="No users found"
#         )
#     return users