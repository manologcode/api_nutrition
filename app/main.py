from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
import logging
from app.config import settings
from app.database import engine, Base
from app.routers import ingredients, commercial_products, dishes, admin, ingredients_initials
from app.services.local_embedding_service import LocalEmbeddingService

logger = logging.getLogger(__name__)

# Create tables
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title="Commercial Nutrition API",
    description="API for managing ingredients, commercial products, and dishes with nutritional calculations",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


@app.on_event("startup")
async def startup_event():
    """Preload the embedding model on startup to avoid delays on first request."""
    try:
        logger.info("Preloading embedding model on startup...")
        embedding_service = LocalEmbeddingService.get_instance()
        logger.info(f"Embedding model loaded successfully. Dimension: {embedding_service.embedding_dim}")
    except Exception as e:
        logger.error(f"Error preloading embedding model: {e}")
        # Don't fail startup, just log the error

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files for templates (CSS and JS)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATES_DIR = os.path.join(BASE_DIR, "app", "templates")
if os.path.exists(TEMPLATES_DIR):
    app.mount("/templates", StaticFiles(directory=TEMPLATES_DIR), name="templates")

# Include routers
app.include_router(ingredients.router)
app.include_router(commercial_products.router)
app.include_router(dishes.router)
app.include_router(admin.router)
app.include_router(ingredients_initials.router)


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Commercial Nutrition API",
        "version": "1.0.0",
    }


@app.get("/")
def root():
    """Root endpoint with API information."""
    return {
        "message": "Welcome to Commercial Nutrition API",
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/health",
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
    )
