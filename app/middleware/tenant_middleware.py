from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, HTTPException, status
from starlette.responses import JSONResponse
from app.db.session import SessionLocal
from app.db.models.tenant_user import TenantUser
from app.core.auth import get_user_from_token
from app.core.tenant_context import TenantContext


TENANT_PATH_PREFIXES = ["/api/v1/products", "/api/v1/orders",]

class TenantMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path = request.url.path

        # Skip tenant resolution for paths that don't need it
        if not any(path.startswith(prefix) for prefix in TENANT_PATH_PREFIXES):
            return await call_next(request)
        
        db = SessionLocal()
        try:
            # Get user from token
            user = get_user_from_token(request, db)
            
            # Check if tenant ID is provided in headers
            tenant_id = request.headers.get("X-Tenant-ID")
            if not tenant_id:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                    detail="Missing tenant ID")
                
            tenant_user = db.query(TenantUser).filter(
                TenantUser.tenant_id == int(tenant_id),
                TenantUser.user_id == user.id
            ).first()
            if not tenant_user:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                    detail="User does not belong to this tenant")
                
             # Set tenant context in request state   
            request.state.tenant_context = TenantContext(
                tenant_id=tenant_id,
                user_id=user.id,
                role=tenant_user.role
            )
            
            response = await call_next(request)
            return response
        
        except HTTPException as exc:
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={"detail": exc.detail}
            )
        finally:
            db.close()