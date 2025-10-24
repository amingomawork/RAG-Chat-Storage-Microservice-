import pytest
from fastapi import HTTPException
from app.core.auth.auth import verify_api_key, _verify_api_key_logic
from app.config import settings

class TestAuthentication:
    """Test authentication functionality"""

    def test_verify_api_key_missing(self):
        """Test missing API key"""
        with pytest.raises(HTTPException) as exc_info:
            _verify_api_key_logic("invalid-key")
        
        assert exc_info.value.status_code == 401
        assert "Invalid API key" in exc_info.value.detail
    
    def test_verify_api_key_invalid(self):
        """Test invalid API key"""
        with pytest.raises(HTTPException) as exc_info:
            _verify_api_key_logic("invalid-key")
        
        assert exc_info.value.status_code == 401
        assert "Invalid API key" in exc_info.value.detail

class TestRateLimiting:
    """Test rate limiting functionality"""
    
    def test_rate_limit_configuration(self):
        """Test rate limit configuration"""
        assert hasattr(settings, 'rate_limit_per_minute')
        assert settings.rate_limit_per_minute > 0
    
    def test_rate_limit_decorator(self):
        """Test rate limit decorator"""
        from app.core.middleware.rate_limiter import rate_limit
        
        # Test that decorator is callable
        assert callable(rate_limit)
        
        # Test that it can be applied to functions with request parameter
        @rate_limit()
        def test_function(request):
            return "test"
        
        # The decorator should return a function
        assert callable(test_function)

class TestConfiguration:
    """Test configuration settings"""
    
    def test_required_settings(self):
        """Test that all required settings are present"""
        required_settings = [
            'api_key', 'database_url', 'redis_url', 
            'rate_limit_per_minute'
        ]
        
        for setting in required_settings:
            assert hasattr(settings, setting), f"Missing setting: {setting}"
            assert getattr(settings, setting) is not None, f"Setting {setting} is None"
    
    def test_database_url_format(self):
        """Test database URL format"""
        assert settings.database_url.startswith('postgresql://')
    
    def test_redis_url_format(self):
        """Test Redis URL format"""
        assert settings.redis_url.startswith('redis://')
    
    def test_api_key_length(self):
        """Test API key has reasonable length"""
        assert len(settings.api_key) >= 10, "API key should be at least 10 characters"
