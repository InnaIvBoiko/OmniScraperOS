"""
app package
-----------
OmniScraper OS application package.

This package contains the main application logic organized in the following modules:
- api/: FastAPI routers for REST endpoints
- agents/: LangGraph AI agents for job search, web search, and data management
- core/: Configuration, database setup, and security utilities
- models/: SQLAlchemy ORM models and Pydantic schemas
- ui/: Reflex frontend components, pages, and state management

The application follows a clean architecture pattern with separation of concerns:
- Data layer (models)
- Business logic (agents)
- API layer (api)
- UI layer (ui)
- Infrastructure (core)
"""