"""
Label Vision Backend - FastAPI Application
Main entry point for the application
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import logging
from logging.handlers import RotatingFileHandler
import os
from pathlib import Path

# Import routers
from app.api.routes import auth, uploads, scans, history, health
from app.core.config import settings
from app.core.database import engine, Base, get_db
from app.core.lifespan import lifespan

# Setup logging
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)

logging.basicConfig(
    level=settings.LOG_LEVEL,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        RotatingFileHandler(
            filename=log_dir / "app.log",
            maxBytes=1024 * 1024 * 10,  # 10MB
            backupCount=5
        ),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)
logger.info("Database tables created/verified")

# Initialize FastAPI app with lifespan
app = FastAPI(
    title="Label Vision API",
    description="Backend API for Label Vision scanning application",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add trusted host middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"]
)

# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(uploads.router, prefix="/_create/api/upload", tags=["Upload"])
app.include_router(scans.router, prefix="/api/scans", tags=["Scans"])
app.include_router(history.router, prefix="/api/history", tags=["History"])

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": "Label Vision API",
        "version": "1.0.0",
        "status": "running"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
