"""
tests/test_api_todos.py
------------------------
Unit tests for the /api/todos/* endpoints.
Covers all priority levels: low, medium, high, critical.
"""

import pytest


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _create_todo(client, **overrides) -> dict:
    payload = {"task": "Apply to Google", "priority": "high", **overrides}
    resp = client.post("/api/todos/", json=payload)
    assert resp.status_code == 200, resp.text
    return resp.json()


# ---------------------------------------------------------------------------
# POST /api/todos/
# ---------------------------------------------------------------------------


def test_create_todo_success(client):
    """A valid to-do payload should be created with is_completed=False."""
    data = _create_todo(client)
    assert data["task"] == "Apply to Google"
    assert data["priority"] == "high"
    assert data["is_completed"] is False
    assert "id" in data


def test_create_todo_all_priority_levels(client):
    """All four priority levels should be accepted."""
    for priority in ("low", "medium", "high", "critical"):
        resp = client.post("/api/todos/", json={"task": f"{priority} task", "priority": priority})
        assert resp.status_code == 200
        assert resp.json()["priority"] == priority


def test_create_todo_invalid_priority(client):
    """An invalid priority value should return HTTP 422."""
    resp = client.post("/api/todos/", json={"task": "Bad priority", "priority": "urgent"})
    assert resp.status_code == 422


def test_create_todo_missing_task(client):
    """Omitting 'task' should return HTTP 422."""
    resp = client.post("/api/todos/", json={"priority": "low"})
    assert resp.status_code == 422


# ---------------------------------------------------------------------------
# GET /api/todos/
# ---------------------------------------------------------------------------


def test_list_todos_returns_list(client):
    resp = client.get("/api/todos/")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_list_todos_excludes_completed_by_default(client):
    """Without include_completed=true, completed items must not appear."""
    todo = _create_todo(client, task="Done item", priority="low")
    client.patch(f"/api/todos/{todo['id']}/complete")

    ids = [t["id"] for t in client.get("/api/todos/").json()]
    assert todo["id"] not in ids


def test_list_todos_includes_completed_with_flag(client):
    """include_completed=true should return both completed and active items."""
    todo = _create_todo(client, task="Completed task", priority="medium")
    client.patch(f"/api/todos/{todo['id']}/complete")

    ids = [t["id"] for t in client.get("/api/todos/?include_completed=true").json()]
    assert todo["id"] in ids


def test_list_todos_filter_by_priority(client):
    """Priority filter should return only matching items."""
    _create_todo(client, task="Critical item", priority="critical")
    results = client.get("/api/todos/?priority=critical").json()
    assert all(t["priority"] == "critical" for t in results)


# ---------------------------------------------------------------------------
# GET /api/todos/{id}
# ---------------------------------------------------------------------------


def test_get_todo_by_id(client):
    created = _create_todo(client, task="Specific Task")
    resp = client.get(f"/api/todos/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["id"] == created["id"]


def test_get_nonexistent_todo_returns_404(client):
    assert client.get("/api/todos/999999").status_code == 404


# ---------------------------------------------------------------------------
# PATCH /api/todos/{id}
# ---------------------------------------------------------------------------


def test_update_todo_priority(client):
    created = _create_todo(client, priority="low")
    resp = client.patch(f"/api/todos/{created['id']}", json={"priority": "critical"})
    assert resp.status_code == 200
    assert resp.json()["priority"] == "critical"


def test_update_todo_task_text(client):
    created = _create_todo(client, task="Old task text")
    resp = client.patch(f"/api/todos/{created['id']}", json={"task": "Updated task text"})
    assert resp.status_code == 200
    assert resp.json()["task"] == "Updated task text"


def test_update_nonexistent_todo_returns_404(client):
    assert client.patch("/api/todos/999999", json={"priority": "high"}).status_code == 404


# ---------------------------------------------------------------------------
# PATCH /api/todos/{id}/complete
# ---------------------------------------------------------------------------


def test_complete_todo(client):
    created = _create_todo(client, task="Finish resume", priority="critical")
    resp = client.patch(f"/api/todos/{created['id']}/complete")
    assert resp.status_code == 200
    assert resp.json()["is_completed"] is True


def test_complete_nonexistent_todo_returns_404(client):
    assert client.patch("/api/todos/999999/complete").status_code == 404


# ---------------------------------------------------------------------------
# DELETE /api/todos/{id}
# ---------------------------------------------------------------------------


def test_delete_todo(client):
    created = _create_todo(client, task="Temp task")
    assert client.delete(f"/api/todos/{created['id']}").status_code == 204
    assert client.get(f"/api/todos/{created['id']}").status_code == 404


def test_delete_nonexistent_todo_returns_404(client):
    assert client.delete("/api/todos/999999").status_code == 404
