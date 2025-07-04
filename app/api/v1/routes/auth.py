from fastapi import APIRouter, Depends, status, Request
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.db.crud.user import get_user_by_email
from app.core.security import verify_password
from app.core.token import create_access_token
from app.core.oauth import oauth
from app.db.schemas.user import UserCreate
from app.db.crud.user import create_user
from app.exceptions.http_exceptions import (
    InvalidCredentialsException,
    OAuthAuthenticationException,
    OAuthEmailRetrievalException,
    OAuthTokenException,
    InternalServerException
)


router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login",)
def login(
    db: Session = Depends(get_db),
    user_credentials: OAuth2PasswordRequestForm = Depends()):
    user = get_user_by_email(db, user_credentials.username)
    if not user or not verify_password(user_credentials.password, user.password):
        raise InvalidCredentialsException()
    access_token = create_access_token(data={"user_id": user.id})
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/google")
async def login_google(request: Request):
    redirect_uri = request.url_for('auth_google_callback')
    return await oauth.google.authorize_redirect(request, redirect_uri)

@router.get("/google/callback")
async def auth_google_callback(request: Request, db: Session = Depends(get_db)):
    token = await oauth.google.authorize_access_token(request)
    user_info = token.get('userinfo')
 
    if not user_info:
        raise OAuthAuthenticationException("Google")
    
    user = get_user_by_email(db, user_info['email'])
    if not user:
        user = create_user(
            db,
            UserCreate(
                email=user_info['email'],
                password="oauth", # Placeholder password, as OAuth users don't have a password
                phone_number=None,
            )
        )
 
    access_token = create_access_token(data={"user_id": user.id})
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/facebook")
async def login_facebook(request: Request):
    redirect_uri = request.url_for('auth_facebook_callback')
    return await oauth.facebook.authorize_redirect(request, redirect_uri)

@router.get("/facebook/callback")
async def auth_facebook_callback(request: Request, db: Session = Depends(get_db)):
    try:
        token = await oauth.facebook.authorize_access_token(request)
        print("Facebook Token:", token)
        
        if 'access_token' not in token:
            raise OAuthTokenException("Facebook")
        
        # Make a request to Facebook Graph API to get user info
        resp = await oauth.facebook.get('me?fields=id,name,email', token=token)
        user_info = resp.json()
        print("Facebook User Info:", user_info)
        
        if not user_info or 'email' not in user_info:
            raise OAuthEmailRetrievalException("Facebook")
        
        user = get_user_by_email(db, user_info['email'])
        if not user:
            user = create_user(
                db,
                UserCreate(
                    email=user_info['email'],
                    password="oauth",  # Placeholder password, as OAuth users don't have a password
                    phone_number=None,
                )
            )

        access_token = create_access_token(data={"user_id": user.id})
        return {"access_token": access_token, "token_type": "bearer"}
        
    except (OAuthTokenException, OAuthEmailRetrievalException):
        # Re-raise our custom exceptions
        raise
    except Exception as e:
        print(f"Facebook OAuth Error: {str(e)}")
        raise InternalServerException(f"Facebook authentication failed: {str(e)}")