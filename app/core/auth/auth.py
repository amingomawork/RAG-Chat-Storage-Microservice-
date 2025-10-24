from fastapi import HTTPException, status, Header
import os

def _verify_api_key_logic(api_key: str) -> str:
    """Core logic for API key verification"""
    expected_key = os.getenv("API_KEY", "your-secret-api-key-here")
    
    if api_key != expected_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    return api_key

def verify_api_key(x_api_key: str = Header(..., alias="X-API-Key")):
    """Verify API key from header"""
    return _verify_api_key_logic(x_api_key)