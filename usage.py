
from fastapi import Depends
from sqlalchemy.orm import Session
from models import Usage, APIKey
from auth import get_api_key
from database import get_db

def log_usage(
    api_key: APIKey = Depends(get_api_key),
    db: Session = Depends(get_db)
):
    usage_record = Usage(
        tenant_id=api_key.tenant_id,
        api_key_id=api_key.id
    )
    db.add(usage_record)
    db.commit()
    return usage_record
