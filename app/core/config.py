from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database settings
    database_hostname: str
    database_port: str
    database_password: str
    database_name: str
    database_username: str
    
    # Security settings
    secret_key: str
    algorithm: str
    access_token_expire_minutes: str
    
    # OAuth settings
    GOOGLE_CLIENT_ID: str
    GOOGLE_CLIENT_SECRET: str
    GOOGLE_SECRET_KEY: str
    FACEBOOK_APP_ID: str
    FACEBOOK_APP_SECRET: str
    
    # Email settings
    EMAIL_HOST: str = "smtp.gmail.com"
    EMAIL_PORT: int = 587
    EMAIL_USERNAME: str
    EMAIL_PASSWORD: str
    
    # Celery settings
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"
    
    # Frontend URL
    FRONTEND_URL: str = "localhost:8000"
    
    # Payment settings
    PAYSTACK_PUBLIC_KEY: str
    PAYSTACK_SECRET_KEY: str
    
    class Config:
        env_file=".env"
    
settings = Settings()
