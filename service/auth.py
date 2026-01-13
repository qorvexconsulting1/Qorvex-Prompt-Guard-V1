from fastapi import Security, HTTPException, status
from fastapi.security.api_key import APIKeyHeader
import os

API_KEY_NAME = "X-QSAF-API-Key"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

# In production, fetch from Vault or Database
VALID_API_KEYS = {
    "test-client-id": "qsaf-dev-key-12345", 
    "admin": os.getenv("QSAF_ADMIN_KEY", "admin-secret")
}

async def get_api_key(api_key_header: str = Security(api_key_header)):
    if not api_key_header:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Missing API Key"
        )
    
    # Check if key exists in valid set
    # In real world, use constant-time comparison or hash check
    if api_key_header not in VALID_API_KEYS.values():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API Key"
        )
        
    return api_key_header
