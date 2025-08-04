from fastapi import HTTPException, Request, status
from sqlalchemy.orm import Session
from app.core.token import verify_access_token
from app.db.schemas.token import TokenData
from app.db.schemas.user import ChangePassword
from app.core.security import verify_password, hash_password
from app.db.models.user import User
from app.exceptions.http_exceptions import (UserNotAuthenticatedException, 
                                            ValidationException)


def change_password(
    db: Session,
    user: User,
    payload: ChangePassword
) -> bool:
    if not user:
        raise UserNotAuthenticatedException()
    if not verify_password(payload.old_password, user.password):
        raise ValidationException("Old password is incorrect")
    user.password = hash_password(payload.new_password)
    user.token_version += 1
    db.commit()
    return True


