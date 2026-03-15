"""
tests/test_api_notes.py
------------------------
Unit tests for the /api/notes/* endpoints.
"""

import pytest


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _create_note(client, **overrides) -> dict:
    payload = {
        "title": "Interview Prep",
        "content": "Study system design and behavioural questions.",
        "tags": "interview,study",
        **overrides,
    }
    resp = client.post("/api/notes/", json=payload)
    assert resp.status_code == 200, resp.text
    return resp.json()


# ---------------------------------------------------------------------------
# POST /api/notes/
# ---------------------------------------------------------------------------


def test_create_note_success(client):
    """A valid note payload should be persisted and returned."""
    data = _create_note(client)
    assert data["title"] == "Interview Prep"
    assert data["tags"] == "interview,study"
    assert "id" in data
    assert "created_at" in data


def test_create_note_minimal(client):
    """A note requires only a title."""
    resp = client.post("/api/notes/", json={"title": "Quick Thought"})
    assert resp.status_code == 200
    assert resp.json()["content"] is None


def test_create_note_missing_title(client):
    """Omitting 'title' should return HTTP 422."""
    resp = client.post("/api/notes/", json={"content": "No title here"})
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# GET /api/notes/
# ---------------------------------------------------------------------------


def test_list_notes_returns_list(client):
    resp = client.get("/api/notes/")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_list_notes_tag_filter(client):
    """Tag filter should return only notes whose tags field contains the query."""
    _create_note(client, title="Note A", tags="offer,salary")
    _create_note(client, title="Note B", tags="interview")

    results = client.get("/api/notes/?tag=offer").json()
    assert all("offer" in n["tags"] for n in results)


# ---------------------------------------------------------------------------
# GET /api/notes/{id}
# ---------------------------------------------------------------------------


def test_get_note_by_id(client):
    created = _create_note(client, title="Specific Note")
    resp = client.get(f"/api/notes/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["id"] == created["id"]


def test_get_nonexistent_note_returns_404(client):
    assert client.get("/api/notes/999999").status_code == 404


# ---------------------------------------------------------------------------
# PATCH /api/notes/{id}
# ---------------------------------------------------------------------------


def test_update_note_title(client):
    created = _create_note(client, title="Old Title")
    resp = client.patch(f"/api/notes/{created['id']}", json={"title": "New Title"})
    assert resp.status_code == 200
    assert resp.json()["title"] == "New Title"


def test_update_note_tags(client):
    created = _create_note(client)
    resp = client.patch(f"/api/notes/{created['id']}", json={"tags": "updated,tags"})
    assert resp.status_code == 200
    assert resp.json()["tags"] == "updated,tags"


def test_update_nonexistent_note_returns_404(client):
    assert client.patch("/api/notes/999999", json={"title": "x"}).status_code == 404


# ---------------------------------------------------------------------------
# DELETE /api/notes/{id}
# ---------------------------------------------------------------------------


def test_delete_note(client):
    created = _create_note(client, title="Temp Note")
    assert client.delete(f"/api/notes/{created['id']}").status_code == 204
    assert client.get(f"/api/notes/{created['id']}").status_code == 404


def test_delete_nonexistent_note_returns_404(client):
    assert client.delete("/api/notes/999999").status_code == 404
