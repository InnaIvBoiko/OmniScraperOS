"""
main.py
-------
OmniScraper OS — FastAPI application entry point.

Run with:
    uvicorn main:app --reload --port 8000
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import jobs, notes, search, todos
from app.core.config import get_settings
from app.core.database import Base, engine

settings = get_settings()

# Create all database tables on startup (safe to call repeatedly — no-op if tables exist).
Base.metadata.create_all(bind=engine)

# ---------------------------------------------------------------------------
# FastAPI application
# ---------------------------------------------------------------------------

app = FastAPI(
    title="OmniScraper OS",
    description=(
        "AI-powered job search, web research, and personal productivity platform. "
        "Powered by LangGraph agents, SerpApi, Google CSE, and YouTube Data API."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ---------------------------------------------------------------------------
# CORS Middleware
# ---------------------------------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,  # Restrict to known origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# API Routers
# ---------------------------------------------------------------------------

app.include_router(jobs.router, prefix="/api")
app.include_router(notes.router, prefix="/api")
app.include_router(todos.router, prefix="/api")
app.include_router(search.router, prefix="/api")


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

@app.get("/health", tags=["Health"])
def health_check():
    """Simple liveness probe — returns 200 OK when the server is running."""
    return {"status": "ok", "service": "OmniScraper OS", "version": "1.0.0"}
