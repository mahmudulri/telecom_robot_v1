from fastapi import Header, HTTPException
from app.core.config import API_SECRET_KEY

def verify_api_key(x_api_key: str = Header(None)):
    if not x_api_key or x_api_key != API_SECRET_KEY:
        raise HTTPException(status_code=403, detail="Unauthorized")