"""
FastAPI Main Entry Point for AI Patient Recovery & Follow-Up Automation System

This is the core application that orchestrates all services and API routes.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from app.core.config import settings
from app.core.logger import logger
from app.services.llm_service import get_llm_service

# ============================================================================
# LIFESPAN EVENTS - Initialize/Cleanup on startup and shutdown
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Handle FastAPI startup and shutdown events.
    
    Startup:
    - Initialize LLM service
    - Verify Groq API connectivity
    - Setup logging
    
    Shutdown:
    - Cleanup resources
    """
    logger.info("=" * 60)
    logger.info("[HOSPITAL] AI Patient Recovery & Follow-Up Automation System")
    logger.info("=" * 60)
    logger.info(f"[ENV] Environment: {settings.ENVIRONMENT}")
    logger.info(f"[AI] LLM Model: {settings.LLM_MODEL}")
    logger.info(f"[CLINIC] Clinic: {settings.CLINIC_NAME}")
    
    # Initialize LLM service and verify connectivity
    try:
        llm_service = await get_llm_service()
        health = await llm_service.check_model_health()
        
        if health:
            logger.info("[OK] All systems initialized successfully")
        else:
            logger.warning("[WARN] LLM service health check failed")
            
    except Exception as e:
        logger.error(f"[ERROR] Startup error: {str(e)}")
        raise
    
    yield
    
    # Cleanup on shutdown
    logger.info("[SHUTDOWN] Shutting down services...")
    logger.info("[OK] Shutdown complete")


# ============================================================================
# CREATE FASTAPI APP
# ============================================================================

app = FastAPI(
    title=settings.API_TITLE,
    description=settings.APP_VERSION,
    version=settings.API_VERSION,
    docs_url=settings.DOCS_URL,
    openapi_url=settings.OPENAPI_URL,
    lifespan=lifespan,
)

# ============================================================================
# MIDDLEWARE
# ============================================================================

# Add CORS middleware for cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.DEBUG else ["localhost", "127.0.0.1"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# HEALTH CHECK ENDPOINT
# ============================================================================

@app.get("/api/health", tags=["System"])
async def health_check():
    """
    Check system health status.
    
    Returns:
        dict: System status including version, environment, and services
    """
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
        "clinic": settings.CLINIC_NAME,
        "llm_model": settings.LLM_MODEL,
    }


# ============================================================================
# ROOT ENDPOINT
# ============================================================================

@app.get("/", tags=["System"])
async def root():
    """Root endpoint - redirects to API documentation."""
    return {
        "message": "[API] Medical AI Assistant - Patient Intake System",
        "docs": "/api/docs",
        "health": "/api/health",
    }


# ============================================================================
# ROOT API ENDPOINT
# ============================================================================

@app.get("/api/", tags=["System"])
async def api_root():
    """API root information."""
    return {
        "title": settings.API_TITLE,
        "version": settings.API_VERSION,
        "description": settings.APP_VERSION,
        "endpoints": {
            "docs": "/api/docs",
            "health": "/api/health",
            "patients": "/api/patients",
            "conversations": "/api/conversations",
            "appointments": "/api/appointments",
            "escalations": "/api/escalations",
        }
    }


# ============================================================================
# ROUTE IMPORTS (Coming in next tasks)
# ============================================================================

# TODO: Import and include routers when they're implemented
# from app.api.routes import patients, conversations, appointments, escalations
# app.include_router(patients.router)
# app.include_router(conversations.router)
# app.include_router(appointments.router)
# app.include_router(escalations.router)


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions."""
    return {
        "error": exc.detail,
        "status_code": exc.status_code,
    }


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle unexpected exceptions."""
    logger.error(f"Unexpected error: {str(exc)}")
    return {
        "error": "Internal server error",
        "status_code": 500,
    }


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
