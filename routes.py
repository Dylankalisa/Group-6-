
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from auth import get_current_user, get_tenant_id, requires_role
from rate_limiter import rate_limiter
from models import User
from usage import log_usage
from database import get_db

router = APIRouter()

@router.get("/")
def read_root():
    return {"message": "Welcome to the SaaS API Gateway"}

@router.get("/public")
def public_endpoint():
    return {"message": "This is a public endpoint"}

@router.get("/protected", dependencies=[Depends(rate_limiter), Depends(log_usage)])
def protected_endpoint(current_user: User = Depends(get_current_user)):
    return {"message": f"Hello, {current_user.username}! This is a protected endpoint."}

@router.get("/tenant", dependencies=[Depends(rate_limiter), Depends(log_usage)])
def tenant_endpoint(tenant_id: str = Depends(get_tenant_id)):
    return {"message": f"This endpoint is for tenant {tenant_id}"}

@router.get("/admin", dependencies=[Depends(requires_role("admin")), Depends(rate_limiter), Depends(log_usage)])
def admin_endpoint(current_user: User = Depends(get_current_user)):
    return {"message": f"Welcome, admin user {current_user.username}!"}

@router.get("/tenant_data", dependencies=[Depends(rate_limiter), Depends(log_usage)])
def get_tenant_data(
    tenant_id: str = Depends(get_tenant_id),
    db: Session = Depends(get_db)
):
    from models import TenantData
    data = db.query(TenantData).filter(TenantData.tenant_id == tenant_id).all()
    return {"data": [d.data for d in data]}
