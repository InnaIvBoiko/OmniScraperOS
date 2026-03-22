"""
app/agents/job_agent.py
-----------------------
JobAgent — fetches job listings from Google Jobs via SerpApi.

LangGraph node contract:
  Reads  : state["job_query"], state["job_location"]
  Writes : state["job_results"] (list[JobResult]), state["job_error"] (str | None)
"""

from typing import Any, Dict, List, Optional, TypedDict

from serpapi.google_search import GoogleSearch

from app.core.config import get_settings
from app.core.security import sanitize_search_query

settings = get_settings()


class JobResult(TypedDict):
    """Structured representation of a single job listing."""
    title: str
    company: str
    location: str
    salary_range: Optional[str]
    post_date: Optional[str]
    source_url: Optional[str]


class JobAgent:
    """
    Agent responsible for searching job listings using the SerpApi Google Jobs engine.

    Usage as a LangGraph node:
        agent = JobAgent()
        new_state = agent.run(state)
    """

    def __init__(self) -> None:
        # The API key is read from settings so it is never hard-coded.
        self._api_key = settings.SERPAPI_KEY

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def search_jobs(
        self,
        query: str,
        location: str = "",
        num_results: int = 10,
    ) -> List[JobResult]:
        """
        Query the SerpApi Google Jobs engine and return a normalised list.

        Args:
            query:       Job title / keyword string (sanitised before use).
            location:    Optional location filter (e.g. "Remote", "New York").
            num_results: Maximum number of results to request.

        Returns:
            List of JobResult TypedDicts.

        Raises:
            RuntimeError: If the SerpApi call fails for any reason.
        """
        clean_query = sanitize_search_query(query)
        clean_location = sanitize_search_query(location)

        # SerpApi rejects generic terms like "remote" as location values.
        # If the location is a keyword (not a real city), append it to the
        # query instead and leave the location parameter empty.
        LOCATION_KEYWORDS = {"remote", "hybrid", "on-site", "onsite", "anywhere"}
        if clean_location.lower() in LOCATION_KEYWORDS:
            clean_query = f"{clean_query} {clean_location}"
            clean_location = ""

        params: Dict[str, Any] = {
            "engine": "google_jobs",
            "q": clean_query,
            "api_key": self._api_key,
            "num": str(num_results),
        }
        # Only add location if it's a real place (non-empty after sanitisation)
        if clean_location:
            params["location"] = clean_location

        try:
            search = GoogleSearch(params)
            raw = search.get_dict()
        except Exception as exc:
            raise RuntimeError(f"SerpApi request failed: {exc}") from exc

        results: List[JobResult] = []
        for job in raw.get("jobs_results", []):
            extensions = job.get("detected_extensions", {})
            results.append(
                JobResult(
                    title=job.get("title", "N/A"),
                    company=job.get("company_name", "N/A"),
                    location=job.get("location", "N/A"),
                    salary_range=extensions.get("salary"),
                    post_date=extensions.get("posted_at"),
                    source_url=job.get("share_link") or job.get("apply_link"),
                )
            )

        return results

    # ------------------------------------------------------------------
    # LangGraph node entry point
    # ------------------------------------------------------------------

    def run(self, state: dict) -> dict:
        """
        LangGraph-compatible node function.

        Reads 'job_query' and 'job_location' from state dict.
        Writes 'job_results' and 'job_error' back into the state dict.
        """
        query: str = state.get("job_query", "").strip()
        location: str = state.get("job_location", "")

        if not query:
            state["job_results"] = []
            state["job_error"] = "No query provided to JobAgent."
            return state

        try:
            state["job_results"] = self.search_jobs(query, location)
            state["job_error"] = None
        except RuntimeError as exc:
            state["job_results"] = []
            state["job_error"] = str(exc)

        return state
