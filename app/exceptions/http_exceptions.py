from fastapi import HTTPException, status
from typing import Any, Dict, Optional


class BaseHTTPException(HTTPException):
    """Base HTTP exception class"""
    def __init__(
        self,
        status_code: int,
        detail: str,
        headers: Optional[Dict[str, Any]] = None
    ):
        super().__init__(
            status_code=status_code,
            detail=detail,
            headers=headers
        )


class UserNotFoundException(BaseHTTPException):
    """Raised when a user is not found"""
    def __init__(self, detail: str = "User not found"):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail
        )


class UserAlreadyExistsException(BaseHTTPException):
    """Raised when trying to create a user that already exists"""
    def __init__(self, detail: str = "Email already registered"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail
        )


class InvalidCredentialsException(BaseHTTPException):
    """Raised when authentication credentials are invalid"""
    def __init__(self, detail: str = "Invalid credentials"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"}
        )


class UserNotAuthenticatedException(BaseHTTPException):
    """Raised when user is not authenticated"""
    def __init__(self, detail: str = "User not authenticated"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"}
        )


class UserUpdateFailedException(BaseHTTPException):
    """Raised when user update fails"""
    def __init__(self, detail: str = "Failed to update user"):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=detail
        )


class OAuthAuthenticationException(BaseHTTPException):
    """Raised when OAuth authentication fails"""
    def __init__(self, provider: str, detail: Optional[str] = None):
        if not detail:
            detail = f"Invalid {provider} authentication"
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"}
        )


class OAuthEmailRetrievalException(BaseHTTPException):
    """Raised when email cannot be retrieved from OAuth provider"""
    def __init__(self, provider: str):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Could not retrieve email from {provider}",
            headers={"WWW-Authenticate": "Bearer"}
        )


class OAuthTokenException(BaseHTTPException):
    """Raised when OAuth token is invalid or missing"""
    def __init__(self, provider: str):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"No access token received from {provider}",
            headers={"WWW-Authenticate": "Bearer"}
        )


class InternalServerException(BaseHTTPException):
    """Raised for internal server errors"""
    def __init__(self, detail: str = "Internal server error"):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail
        )


class DatabaseException(BaseHTTPException):
    """Raised when database operations fail"""
    def __init__(self, detail: str = "Database operation failed"):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=detail
        )


class ValidationException(BaseHTTPException):
    """Raised when validation fails"""
    def __init__(self, detail: str = "Validation failed"):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail
        )
