from fastapi import APIRouter, Depends, status, Request
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.db.crud.user import get_user_by_email
from app.core.security import verify_password
from app.core.token import create_access_token, verify_password_reset_token
from app.core.oauth import oauth
from app.db.schemas.user import ChangePassword, UserCreate
from app.db.schemas.auth import PasswordResetRequest
from app.db.crud.user import create_user
from app.utils.utils import change_password as change_user_password
from app.tasks.email import send_password_change_confirmation, send_password_reset_email
from app.exceptions.http_exceptions import (
    InvalidCredentialsException,
    OAuthAuthenticationException,
    OAuthEmailRetrievalException,
    OAuthTokenException,
    InternalServerException,
    UserNotAuthenticatedException,
    UserNotFoundException,
)


router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login",)
def login(
    db: Session = Depends(get_db),
    user_credentials: OAuth2PasswordRequestForm = Depends()
):
    user = get_user_by_email(db, user_credentials.username)
    if not user or not verify_password(user_credentials.password, user.password):
        raise InvalidCredentialsException()
    access_token = create_access_token(data={"user_id": user.id,
                                             "token_version": user.token_version})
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

    access_token = create_access_token(data={"user_id": user.id,
                                             "token_version": user.token_version})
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

        access_token = create_access_token(data={"user_id": user.id,
                                                 "token_version": user.token_version})
        return {"access_token": access_token, "token_type": "bearer"}
        
    except (OAuthTokenException, OAuthEmailRetrievalException):
        # Re-raise our custom exceptions
        raise
    except Exception as e:
        print(f"Facebook OAuth Error: {str(e)}")
        raise InternalServerException(f"Facebook authentication failed: {str(e)}")

@router.post("/request-password-reset", status_code=status.HTTP_200_OK)
def request_password_reset(payload: PasswordResetRequest,
                           db: Session = Depends(get_db)):
    user = get_user_by_email(db, payload.email)
    if not user:
        raise UserNotFoundException()
    token_data = {"user_id": user.id, 
                  "email": user.email,
                  "token_version": user.token_version}
    token = create_access_token(data=token_data)
    send_password_reset_email.delay(to_email=user.email,
                                    reset_token=token,
                                    user_name=user.email.split('@')[0])
    return {"message": "Password reset email sent",
            "status": "success",
            "email": user.email}

@router.post("/reset-password", status_code=status.HTTP_200_OK)
def reset_password(
    token: str,
    payload: ChangePassword,
    db: Session = Depends(get_db),
):
    # Verify the token
    current_user = verify_password_reset_token(token, db)
    if not current_user:
        raise UserNotAuthenticatedException("Invalid or expired token")
    
    # Change the user's password
    if change_user_password(db, current_user, payload):
        # Send password change confirmation email asynchronously
        send_password_change_confirmation.delay(current_user.email, current_user.email.split('@')[0])
    return {"message": "Password Updated Successfully", "user": current_user}