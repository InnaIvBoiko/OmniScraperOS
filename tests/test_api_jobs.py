"""
tests/test_api_jobs.py
-----------------------
Unit tests for the /api/jobs/* endpoints.
All tests use the SQLite in-memory database via the `client` fixture.
"""

import pytest


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _create_job(client, **overrides) -> dict:
    """Helper to POST a job and return the parsed response."""
    payload = {
        "title": "Senior Python Developer",
        "company": "TechCorp",
        "location": "Remote",
        "salary_range": "$120k–$160k",
        "post_date": "2 days ago",
        "source_url": "https://example.com/job/1",
        **overrides,
    }
    resp = client.post("/api/jobs/", json=payload)
    assert resp.status_code == 200, resp.text
    return resp.json()


# ---------------------------------------------------------------------------
# POST /api/jobs/
# ---------------------------------------------------------------------------


def test_create_job_success(client):
    """A valid job payload should be created and return all fields."""
    data = _create_job(client)
    assert data["title"] == "Senior Python Developer"
    assert data["company"] == "TechCorp"
    assert data["status"] == "saved"
    assert "id" in data
    assert "created_at" in data


def test_create_job_minimal_fields(client):
    """Creating a job with only required fields (title + company) should succeed."""
    resp = client.post("/api/jobs/", json={"title": "Analyst", "company": "FinCo"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["salary_range"] is None


def test_create_job_missing_required_field(client):
    """Omitting 'title' should return HTTP 422 Unprocessable Entity."""
    resp = client.post("/api/jobs/", json={"company": "NoCo"})
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# GET /api/jobs/
# ---------------------------------------------------------------------------


def test_list_jobs_returns_list(client):
    """GET /api/jobs/ should always return a list."""
    resp = client.get("/api/jobs/")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_list_jobs_filter_by_status(client):
    """Status filter should return only jobs matching that status."""
    _create_job(client, title="Job A")
    job_b = _create_job(client, title="Job B")

    # Update job_b to applied
    client.patch(f"/api/jobs/{job_b['id']}", json={"status": "applied"})

    applied = client.get("/api/jobs/?status=applied").json()
    assert all(j["status"] == "applied" for j in applied)


# ---------------------------------------------------------------------------
# GET /api/jobs/{id}
# ---------------------------------------------------------------------------


def test_get_job_by_id(client):
    """Fetching a job by its ID should return that exact job."""
    created = _create_job(client, title="DevOps Engineer")
    resp = client.get(f"/api/jobs/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["id"] == created["id"]


def test_get_nonexistent_job_returns_404(client):
    """Requesting a non-existent job ID should return HTTP 404."""
    assert client.get("/api/jobs/999999").status_code == 404


# ---------------------------------------------------------------------------
# PATCH /api/jobs/{id}
# ---------------------------------------------------------------------------


def test_update_job_status_to_applied(client):
    """PATCH should update the job status from 'saved' to 'applied'."""
    created = _create_job(client)
    resp = client.patch(f"/api/jobs/{created['id']}", json={"status": "applied"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "applied"


def test_update_nonexistent_job_returns_404(client):
    """PATCH on a missing job should return HTTP 404."""
    resp = client.patch("/api/jobs/999999", json={"status": "applied"})
    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# DELETE /api/jobs/{id}
# ---------------------------------------------------------------------------


def test_delete_job(client):
    """Deleting a job should return 204 and make it unfetchable."""
    created = _create_job(client, title="QA Engineer")
    del_resp = client.delete(f"/api/jobs/{created['id']}")
    assert del_resp.status_code == 204
    assert client.get(f"/api/jobs/{created['id']}").status_code == 404


def test_delete_nonexistent_job_returns_404(client):
    """DELETE on a missing job should return HTTP 404."""
    assert client.delete("/api/jobs/999999").status_code == 404


# ---------------------------------------------------------------------------
# Health check (smoke test)
# ---------------------------------------------------------------------------


def test_health_endpoint(client):
    """The /health endpoint should return 200 and the service name."""
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["service"] == "OmniScraper OS"
