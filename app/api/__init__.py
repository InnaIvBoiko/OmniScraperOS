"""
app.api package
---------------
FastAPI routers for OmniScraper OS REST API endpoints.

This package contains the HTTP API layer that handles client requests
and coordinates with the LangGraph agents and database operations.

Modules:
- jobs.py: Job search and management endpoints
- notes.py: Note CRUD operations
- todos.py: Todo list management with priority levels
- search.py: Web and video search via Google APIs

All routers follow RESTful conventions and include:
- Pydantic validation for request/response bodies
- SQLAlchemy session dependency injection
- Error handling with appropriate HTTP status codes
- OpenAPI documentation via FastAPI auto-generation
"""