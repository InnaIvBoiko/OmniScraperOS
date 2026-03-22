"""
app.core package
----------------
Core infrastructure utilities for OmniScraper OS.

This package contains the foundational components that support
the entire application:

Modules:
- config.py: Application settings and environment variable management
- database.py: SQLAlchemy engine, session factory, and ORM base
- security.py: Input sanitization and API key security utilities

Design principles:
- Single responsibility: Each module has a focused purpose
- Dependency injection: Database sessions provided via FastAPI dependencies
- Security first: All user inputs are sanitized, API keys are masked
- Configuration centralized: All settings loaded from .env file
- Type safety: Pydantic models for configuration validation
"""