"""
tests/conftest.py
-----------------
Shared PyTest fixtures for OmniScraper OS tests.

Strategy:
  - Use an in-memory SQLite database for speed and isolation.
  - Override the FastAPI `get_db` dependency so routes hit the test DB.
  - Each test function gets a fresh session; tables are created once per session.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from main import app

# ---------------------------------------------------------------------------
# In-memory SQLite test database
# ---------------------------------------------------------------------------

SQLITE_TEST_URL = "sqlite:///./test_omniscraper.db"

test_engine = create_engine(
    SQLITE_TEST_URL,
    connect_args={"check_same_thread": False},  # Required for SQLite + threading
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session", autouse=True)
def create_test_tables():
    """Create all tables once for the test session; drop them on teardown."""
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture()
def db_session():
    """Yield a fresh SQLAlchemy session for each test, rolled back after use."""
    connection = test_engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture()
def client(db_session):
    """
    FastAPI TestClient with the `get_db` dependency overridden to use
    the test session, so all API calls hit the in-memory SQLite DB.
    """

    def _override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = _override_get_db

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()
