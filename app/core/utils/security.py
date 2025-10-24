"""
Security utilities
"""
import hashlib
import secrets
from app.config import settings

def generate_api_key() -> str:
    """Generate a secure API key"""
    return secrets.token_urlsafe(32)

def hash_api_key(api_key: str) -> str:
    """Hash an API key for secure storage"""
    return hashlib.sha256(api_key.encode()).hexdigest()

def verify_api_key_hash(api_key: str, hashed_key: str) -> bool:
    """Verify an API key against its hash"""
    return hash_api_key(api_key) == hashed_key

def get_current_api_key() -> str:
    """Get the current API key from settings"""
    return settings.api_key
