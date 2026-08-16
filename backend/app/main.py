from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
import logging

from app.core.config import settings
from app.api.routes import patients, vapi

# Configure logging
logging.basicConfig(level=settings.log_level)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description="Voice-based AI patient registration system"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(patients.router)
app.include_router(vapi.router)


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {
        "success": True,
        "data": {
            "status": "healthy"
        }
    }


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "success": True,
        "data": {
            "message": "CareCloud Patient Registration API",
            "docs": "/docs",
            "health": "/health"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
