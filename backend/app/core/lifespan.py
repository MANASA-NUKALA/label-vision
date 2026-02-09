"""Application lifespan management"""
from contextlib import asynccontextmanager
import logging

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app):
    """
    Manage app startup and shutdown events
    """
    # Startup
    logger.info("Starting Label Vision API")
    yield
    # Shutdown
    logger.info("Shutting down Label Vision API")
