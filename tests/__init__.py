"""
tests package
-------------
Test suite for OmniScraper OS.

This package contains comprehensive tests for all application components
using PyTest framework with proper isolation and mocking.

Test files:
- conftest.py: Shared fixtures for database and client setup
- test_agents.py: Unit tests for LangGraph agents with API mocking
- test_api_jobs.py: Integration tests for job API endpoints
- test_api_notes.py: Integration tests for note API endpoints  
- test_api_todos.py: Integration tests for todo API endpoints

Testing strategy:
- Unit tests: Individual components in isolation with mocks
- Integration tests: API endpoints with real database operations
- In-memory SQLite: Fast, isolated test database per test
- API mocking: External services (SerpApi, Google APIs) are mocked
- Fixtures: Automatic setup/teardown with dependency injection override

Test database:
Uses SQLite in-memory database that's created fresh for each test,
ensuring complete isolation. The FastAPI dependency system is
overridden to inject the test database session.

Coverage targets:
- All API endpoints (happy path + error cases)
- All agent functions (success + failure scenarios) 
- Security utilities (input sanitization)
- Database models and relationships
"""