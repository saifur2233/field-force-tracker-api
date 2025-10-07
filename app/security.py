import os
from fastapi import Header, HTTPException, status

API_KEY = os.getenv("API_KEY", "dev-mobile-key")
ADMIN_API_KEY = os.getenv("ADMIN_API_KEY", "dev-admin-key")

async def require_api_key(x_api_key: str | None = Header(default=None)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")
    return True

async def require_admin_api_key(x_api_key: str | None = Header(default=None)):
    if x_api_key != ADMIN_API_KEY:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Admin key required")
    return True
