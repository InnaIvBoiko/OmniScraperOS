"""
app.models package
------------------
Data models and schemas for OmniScraper OS.

This package defines the data layer of the application with both
SQLAlchemy ORM models and Pydantic validation schemas.

Modules:
- database.py: SQLAlchemy ORM models (Job, Note, Todo) with relationships
- schemas.py: Pydantic schemas for API request/response validation

Model relationships:
- Job 1:N Note (a job can have multiple notes)
- Todo is independent (no foreign key relationships)

Schema patterns:
Each entity has 4 schema variants:
- Base: Common fields shared between create/update
- Create: Fields accepted on POST requests
- Update: Optional fields for PATCH requests  
- Response: Complete model returned to clients (includes DB-generated fields)

All schemas use Pydantic v2 with field validation, length limits,
and automatic serialization from SQLAlchemy models.
"""