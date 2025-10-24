import redis
from fastapi import HTTPException, Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from app.config import settings

redis_client = redis.from_url(settings.redis_url)

limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=settings.redis_url
)


def rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded):
    """Custom rate limit exceeded handler"""
    raise HTTPException(
        status_code=429,
        detail=f"Rate limit exceeded: {exc.detail}"
    )

limiter._rate_limit_exceeded_handler = rate_limit_exceeded_handler

def rate_limit():
    """Simple rate limit decorator that uses RATE_LIMIT_PER_MINUTE from environment"""
    return limiter.limit(f"{settings.rate_limit_per_minute}/minute")


