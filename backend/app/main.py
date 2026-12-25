"""
Main FastAPI application entry point.
Configures middleware and routers.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import chronology, cliodynamics, graph, patterns, prophecies, texts
from app.config import settings
from app.llm.api import router as llm_router

DESCRIPTION = "Biblical chronology and cliodynamics: sources, interpretations and tested claims"

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=DESCRIPTION,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chronology.router, prefix="/api/v1/chronology", tags=["chronology"])
app.include_router(patterns.router, prefix="/api/v1/patterns", tags=["patterns"])
app.include_router(prophecies.router, prefix="/api/v1/prophecies", tags=["prophecies"])
app.include_router(cliodynamics.router, prefix="/api/v1/cliodynamics", tags=["cliodynamics"])
app.include_router(texts.router, prefix="/api/v1/texts", tags=["texts"])
app.include_router(graph.router, prefix="/api/v1/graph", tags=["graph"])
app.include_router(llm_router, prefix="/api/v1/llm", tags=["llm"])


@app.get("/")
async def root():
    """Root endpoint with system information."""
    return {
        "name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "description": DESCRIPTION,
        "features": ["chronology", "texts", "patterns", "prophecies", "cliodynamics", "graph", "llm"],
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": settings.VERSION}
