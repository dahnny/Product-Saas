from app.core.tenant_context import TenantContext
from app.db.models.tenant_user import TenantUser
from app.db.schemas.token import TokenData
from app.db.session import SessionLocal
from app.core.token import verify_access_token
from app.db.models.user import User
from fastapi import Depends, HTTPException, Request, status, Header
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.db.crud.user import get_user

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
        
def get_current_user(token: str = Depends(oauth2_scheme), 
                    db: Session = Depends(get_db)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    token: TokenData = verify_access_token(token, credentials_exception)
    user = get_user(db, token.id)
    if not user or user.token_version != token.token_version:
        raise credentials_exception
    
    return user

def get_tenant_context(request: Request)-> TenantContext:
    ctx = getattr(request.state, 'tenant_context', None)
    if not ctx:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Tenant context not found"
        )

    return ctx


