"""
tests/test_agents.py
---------------------
Unit tests for the three LangGraph agents:
  - JobAgent    (mocks SerpApi / GoogleSearch)
  - SearchAgent (mocks Google API client build())
  - ManagerAgent (uses the real SQLite test DB via db_session fixture)

External API calls are always mocked so tests run without valid API keys.
"""

from unittest.mock import MagicMock, patch

import pytest

from app.agents.job_agent import JobAgent
from app.agents.manager_agent import ManagerAgent
from app.agents.search_agent import SearchAgent
from app.core.security import mask_api_key, sanitize_input, sanitize_search_query
from app.models.database import Priority


# =============================================================================
# JobAgent
# =============================================================================


class TestJobAgent:

    def test_run_empty_query_returns_error(self):
        """JobAgent must set job_error when no query is provided."""
        agent = JobAgent()
        state = agent.run({"job_query": "", "job_location": ""})
        assert state["job_results"] == []
        assert state["job_error"] is not None

    def test_run_whitespace_only_query(self):
        """Whitespace-only query should be treated the same as empty."""
        agent = JobAgent()
        state = agent.run({"job_query": "   ", "job_location": ""})
        assert state["job_results"] == []
        assert state["job_error"] is not None

    @patch("app.agents.job_agent.GoogleSearch")
    def test_run_success_parses_results(self, mock_cls):
        """On a successful SerpApi response, results should be normalised correctly."""
        mock_instance = MagicMock()
        mock_instance.get_dict.return_value = {
            "jobs_results": [
                {
                    "title": "Backend Engineer",
                    "company_name": "Stripe",
                    "location": "San Francisco, CA",
                    "detected_extensions": {
                        "salary": "$150k–$200k",
                        "posted_at": "3 days ago",
                    },
                    "share_link": "https://stripe.com/jobs/1",
                },
                {
                    "title": "Senior SRE",
                    "company_name": "Google",
                    "location": "New York, NY",
                    "detected_extensions": {},
                },
            ]
        }
        mock_cls.return_value = mock_instance

        agent = JobAgent()
        state = agent.run({"job_query": "backend engineer", "job_location": "SF"})

        assert state["job_error"] is None
        assert len(state["job_results"]) == 2
        assert state["job_results"][0]["title"] == "Backend Engineer"
        assert state["job_results"][0]["salary_range"] == "$150k–$200k"
        assert state["job_results"][1]["salary_range"] is None

    @patch("app.agents.job_agent.GoogleSearch")
    def test_run_handles_api_exception(self, mock_cls):
        """A SerpApi exception should set job_error and return empty results."""
        mock_cls.side_effect = Exception("API quota exceeded")

        agent = JobAgent()
        state = agent.run({"job_query": "python developer", "job_location": ""})

        assert state["job_results"] == []
        assert "quota exceeded" in state["job_error"].lower()

    @patch("app.agents.job_agent.GoogleSearch")
    def test_run_empty_serpapi_response(self, mock_cls):
        """An empty jobs_results list should produce an empty (not errored) state."""
        mock_instance = MagicMock()
        mock_instance.get_dict.return_value = {"jobs_results": []}
        mock_cls.return_value = mock_instance

        agent = JobAgent()
        state = agent.run({"job_query": "unicorn role", "job_location": ""})

        assert state["job_results"] == []
        assert state["job_error"] is None


# =============================================================================
# SearchAgent
# =============================================================================


class TestSearchAgent:

    def test_run_empty_query_returns_error(self):
        """SearchAgent must set search_error when no query is provided."""
        agent = SearchAgent()
        state = agent.run({"search_query": "", "search_type": "web"})
        assert state["search_results"] == []
        assert state["search_error"] is not None

    @patch("app.agents.search_agent.build")
    def test_web_search_parses_results(self, mock_build):
        """Google CSE response items should be normalised with source='google_cse'."""
        mock_service = MagicMock()
        mock_build.return_value = mock_service
        mock_service.cse.return_value.list.return_value.execute.return_value = {
            "items": [
                {
                    "title": "Python Tutorial",
                    "link": "https://python.org",
                    "snippet": "The official Python docs.",
                },
                {
                    "title": "Real Python",
                    "link": "https://realpython.com",
                    "snippet": "Practical Python tutorials.",
                },
            ]
        }

        agent = SearchAgent()
        results = agent.web_search("python tutorial")

        assert len(results) == 2
        assert results[0]["source"] == "google_cse"
        assert results[0]["url"] == "https://python.org"

    @patch("app.agents.search_agent.build")
    def test_video_search_parses_results(self, mock_build):
        """YouTube API response should be normalised with source='youtube'."""
        mock_youtube = MagicMock()
        mock_build.return_value = mock_youtube
        mock_youtube.search.return_value.list.return_value.execute.return_value = {
            "items": [
                {
                    "id": {"videoId": "dQw4w9WgXcQ"},
                    "snippet": {
                        "title": "Python Crash Course",
                        "description": "Learn Python in one video.",
                    },
                }
            ]
        }

        agent = SearchAgent()
        results = agent.video_search("python crash course")

        assert len(results) == 1
        assert "youtube.com/watch?v=dQw4w9WgXcQ" in results[0]["url"]
        assert results[0]["source"] == "youtube"

    @patch("app.agents.search_agent.build")
    def test_run_routes_to_video_search(self, mock_build):
        """When search_type='video', run() must call video_search."""
        mock_youtube = MagicMock()
        mock_build.return_value = mock_youtube
        mock_youtube.search.return_value.list.return_value.execute.return_value = {
            "items": []
        }

        agent = SearchAgent()
        state = agent.run({"search_query": "machine learning", "search_type": "video"})

        assert state["search_error"] is None
        assert state["search_results"] == []

    @patch("app.agents.search_agent.build")
    def test_run_handles_api_exception(self, mock_build):
        """An API exception should populate search_error."""
        mock_build.side_effect = Exception("API key invalid")

        agent = SearchAgent()
        state = agent.run({"search_query": "anything", "search_type": "web"})

        assert state["search_results"] == []
        assert state["search_error"] is not None


# =============================================================================
# ManagerAgent
# =============================================================================


class TestManagerAgent:

    def test_create_todo(self, db_session):
        """ManagerAgent should persist a new Todo with correct fields."""
        agent = ManagerAgent()
        todo = agent.create_todo(db_session, "Write unit tests", Priority.high)

        assert todo.id is not None
        assert todo.task == "Write unit tests"
        assert todo.priority == Priority.high
        assert todo.is_completed is False

    def test_create_todo_default_priority(self, db_session):
        """Default priority should be 'medium'."""
        agent = ManagerAgent()
        todo = agent.create_todo(db_session, "Routine task")
        assert todo.priority == Priority.medium

    def test_complete_todo(self, db_session):
        """complete_todo should flip is_completed to True."""
        agent = ManagerAgent()
        todo = agent.create_todo(db_session, "Submit application", Priority.critical)
        completed = agent.complete_todo(db_session, todo.id)

        assert completed is not None
        assert completed.is_completed is True

    def test_complete_nonexistent_todo_returns_none(self, db_session):
        """complete_todo with a missing ID should return None without error."""
        agent = ManagerAgent()
        assert agent.complete_todo(db_session, 999999) is None

    def test_delete_todo(self, db_session):
        """delete_todo should remove the record and return True."""
        agent = ManagerAgent()
        todo = agent.create_todo(db_session, "Temp task")
        assert agent.delete_todo(db_session, todo.id) is True

    def test_delete_nonexistent_todo_returns_false(self, db_session):
        """delete_todo with a missing ID should return False without error."""
        agent = ManagerAgent()
        assert agent.delete_todo(db_session, 999999) is False

    def test_create_note(self, db_session):
        """ManagerAgent should persist a new Note with all fields."""
        agent = ManagerAgent()
        note = agent.create_note(
            db_session, "Interview Notes", "System design prep", "interview,design"
        )
        assert note.id is not None
        assert note.title == "Interview Notes"
        assert note.tags == "interview,design"

    def test_create_note_linked_to_job(self, db_session):
        """A note can be created with a linked_job_id without error."""
        agent = ManagerAgent()
        # Pass a job ID that doesn't exist in SQLite test DB; FK not enforced in SQLite.
        note = agent.create_note(db_session, "Linked Note", linked_job_id=42)
        assert note.linked_job_id == 42

    def test_get_notes_tag_filter(self, db_session):
        """get_notes with a tag filter should return only matching notes."""
        agent = ManagerAgent()
        agent.create_note(db_session, "Note A", tags="offer,salary")
        agent.create_note(db_session, "Note B", tags="interview")

        results = agent.get_notes(db_session, tag_filter="offer")
        assert all("offer" in n.tags for n in results)

    def test_manager_run_sets_result_key(self):
        """ManagerAgent.run() should populate 'manager_result' in state."""
        agent = ManagerAgent()
        state = agent.run({"manager_action": "list_todos"})
        assert "manager_result" in state
        assert "list_todos" in state["manager_result"]


# =============================================================================
# Security utilities
# =============================================================================


class TestSecurityUtils:

    def test_mask_api_key_long(self):
        key = "sk-abcdefghijklmnopqrstuvwxyz"
        masked = mask_api_key(key)
        assert masked.startswith("sk-a")
        assert masked.endswith("wxyz")
        assert "****" in masked

    def test_mask_api_key_short(self):
        """Keys shorter than 8 chars should be fully masked."""
        assert mask_api_key("abc") == "****"

    def test_sanitize_input_escapes_html(self):
        raw = "<script>alert('xss')</script>"
        clean = sanitize_input(raw)
        assert "<script>" not in clean
        assert "&lt;" in clean

    def test_sanitize_input_removes_null_bytes(self):
        raw = "hello\x00world"
        clean = sanitize_input(raw)
        assert "\x00" not in clean

    def test_sanitize_search_query_removes_injection_chars(self):
        raw = "python jobs <{evil}>"
        clean = sanitize_search_query(raw)
        assert "<" not in clean
        assert "{" not in clean
        assert "}" not in clean
        assert ">" not in clean

    def test_sanitize_search_query_trims_whitespace(self):
        assert sanitize_search_query("  python  ") == "python"

    def test_sanitize_search_query_caps_length(self):
        long_query = "a" * 1000
        assert len(sanitize_search_query(long_query)) == 500
