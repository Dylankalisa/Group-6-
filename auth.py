
from fastapi import Depends, HTTPException, Security
from fastapi.security.api_key import APIKeyHeader
from sqlalchemy.orm import Session
from models import APIKey, User
from database import get_db

API_KEY_NAME = "X-API-KEY"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

def get_api_key_header(
    api_key_header: str = Security(api_key_header),
) -> str:
    if api_key_header:
        return api_key_header
    raise HTTPException(status_code=403, detail="Could not validate credentials")

def get_api_key(
    api_key_header: str = Depends(get_api_key_header),
    db: Session = Depends(get_db)
) -> APIKey:
    db_api_key = db.query(APIKey).filter(APIKey.api_key == api_key_header).first()
    if not db_api_key:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    return db_api_key

def get_current_user(api_key: APIKey = Depends(get_api_key)) -> User:
    return api_key.user

def get_tenant_id(api_key: APIKey = Depends(get_api_key)) -> str:
    return api_key.tenant_id

def requires_role(required_role: str):
    def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role != required_role:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return current_user
    return role_checker
