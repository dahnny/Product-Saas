from jose import jwt, JWTError
from datetime import datetime, timedelta
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.models.user import User
from app.db.schemas.token import TokenData
from app.db.schemas.user import UserResponse
from app.exceptions.http_exceptions import UserNotFoundException


SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = int(settings.access_token_expire_minutes)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

def create_access_token(data:dict): 
    to_encode = data.copy()
    
    expire = datetime.now() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(
        to_encode, 
        SECRET_KEY, 
        algorithm=ALGORITHM
    )
    return encoded_jwt

def verify_access_token(token: str, credentials_exception) -> TokenData:
    # print(token)
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        id: str = payload.get("user_id")
        token_version: int = payload.get("token_version")
        if id is None or token_version is None:
            raise credentials_exception
        token_data = TokenData(id=id, token_version=token_version)
        print(token_data)
    except JWTError:
        raise credentials_exception
    
    return token_data

def verify_password_reset_token(token: str, db: Session) -> User | None:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        id: str = payload.get("user_id")
        email: str = payload.get("email")
        user = db.query(User).filter(User.id == id, User.email == email).first()
        if user is None:
            raise UserNotFoundException("User not found for the provided token")
        return user
    except JWTError:
        raise UserNotFoundException("Invalid or expired token")