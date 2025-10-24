from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Database Configuration
    database_url: str
    redis_url: str
    
    # API Configuration
    api_key: str
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # Server Configuration
    host: str
    port: int
    debug: bool
    
    # Rate Limiting
    rate_limit_per_minute: int
    
    # CORS Configuration (comma-separated string)
    allowed_origins: str
    
    # Logging
    log_level: str
    
    # RAG Configuration
    openai_api_key: str
    chroma_persist_directory: str
    chroma_collection_name: str
    
    model_config = {
        "env_file": ".env",
        "case_sensitive": False,
        "extra": "ignore"  # This will ignore extra environment variables
    }

settings = Settings()