"""
app/core/database.py
--------------------
SQLAlchemy engine, session factory, and dependency-injection helper.
All ORM models import `Base` from here to register their tables.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import get_settings

settings = get_settings()

# Create the SQLAlchemy engine with connection-alive checks before each use.
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # Detects stale connections and reconnects automatically.
    echo=False,          # Set to True to log all SQL statements (useful for debugging).
)

# Session factory — never auto-commit or auto-flush so we control transactions.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Shared declarative base for all SQLAlchemy ORM models."""
    pass


def get_db():
    """
    FastAPI dependency that yields a database session and ensures it is closed
    after the request — even if an exception is raised.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
