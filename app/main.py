from fastapi import FastAPI, HTTPException
from app.api.v1.routes import user, auth, tenant, product
from app.api.v1.routes.orders import order
from starlette.middleware.sessions import SessionMiddleware
from app.middleware.tenant_middleware import TenantMiddleware
from app.core.config import settings
from app.exceptions.handlers import (
    http_exception_handler,
    starlette_http_exception_handler,
    validation_exception_handler,
    general_exception_handler
)
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException


app = FastAPI(title="SaaS API", 
              description="A SaaS API with OAuth authentication")

# Add middleware
app.add_middleware(SessionMiddleware, 
                   secret_key=settings.FACEBOOK_APP_SECRET)
app.add_middleware(TenantMiddleware)

# Add exception handlers
app.add_exception_handler(HTTPException,
                          http_exception_handler)
app.add_exception_handler(StarletteHTTPException, starlette_http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)


@app.get("/")
async def read_root():
    return {"message": "Hello, World!!!!"}  


app.include_router(user.router, prefix="/api/v1", tags=["users"])
app.include_router(auth.router, prefix="/api/v1", tags=["auth"])
app.include_router(tenant.router, prefix="/api/v1", tags=["tenants"])
app.include_router(product.router, prefix="/api/v1", tags=["products"])
app.include_router(order.router, prefix="/api/v1", tags=["orders"])
