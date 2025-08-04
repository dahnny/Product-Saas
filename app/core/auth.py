# app/core/auth.py

from fastapi import Request, HTTPException, status
from app.core.token import verify_access_token  # your existing function
from app.db.schemas.token import TokenData
from app.db.crud.user import get_user               # your user lookup
from app.db.models.user import User
from sqlalchemy.orm import Session

def get_user_from_token(request: Request, db: Session) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise credentials_exception

    token_str = auth_header[len("Bearer "):]
    print(f"Token received: {token_str}")

    # Verify and decode token
    token: TokenData = verify_access_token(token_str, credentials_exception)

    # Fetch user
    user = get_user(db, token.id)
    if not user or user.token_version != token.token_version:
        raise credentials_exception

    return user
