"""
RAG Chat Storage Microservice
A production-ready microservice for storing and managing chat histories with RAG capabilities
"""
from fastapi import FastAPI
from contextlib import asynccontextmanager
import uvicorn

# Core imports
from app.core.database.connection import create_tables
from app.core.middleware.cors import setup_cors
from app.core.exceptions.handlers import global_exception_handler
from app.core.utils.logging_config import logger

# API imports
from app.api.v1.api import api_router

# Configuration
from app.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("🚀 Starting RAG Chat Storage Microservice")
    
    try:
        # Create database tables
        create_tables()
        logger.info("✅ Database tables created successfully")
    except Exception as e:
        logger.error(f"❌ Error creating database tables: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("🛑 Shutting down RAG Chat Storage Microservice")

# Create FastAPI application
app = FastAPI(
    title="RAG Chat Storage Microservice",
    description="A production-ready microservice for storing and managing chat histories with RAG capabilities",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Setup middleware
setup_cors(app)

# Add global exception handler
app.add_exception_handler(Exception, global_exception_handler)

# Include API v1 router
app.include_router(api_router, prefix="/api/v1")

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "RAG Chat Storage Microservice",
        "version": "1.0.0",
        "api_version": "v1",
        "status": "running",
        "docs": "/docs",
        "health": "/api/v1/health",
        "endpoints": {
            "sessions": "/api/v1/sessions",
            "messages": "/api/v1/messages", 
            "rag": "/api/v1/rag",
            "health": "/api/v1/health"
        }
    }

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info"
    )