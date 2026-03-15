"""
app/agents/search_agent.py
--------------------------
SearchAgent — performs web research via two backends:
  - Google Custom Search Engine (CSE)  →  search_type = "web"
  - YouTube Data API v3                →  search_type = "video"

LangGraph node contract:
  Reads  : state["search_query"], state["search_type"]
  Writes : state["search_results"] (list[SearchResult]), state["search_error"] (str | None)
"""

from typing import List, Optional, TypedDict

from googleapiclient.discovery import build

from app.core.config import get_settings
from app.core.security import sanitize_search_query

settings = get_settings()


class SearchResult(TypedDict):
    """Normalised search result shared by both web and video backends."""
    title: str
    url: str
    snippet: Optional[str]
    source: str  # "google_cse" or "youtube"


class SearchAgent:
    """
    Agent responsible for web and video research.

    Usage as a LangGraph node:
        agent = SearchAgent()
        new_state = agent.run(state)
    """

    def __init__(self) -> None:
        self._google_api_key = settings.GOOGLE_API_KEY
        self._google_cse_id = settings.GOOGLE_CSE_ID
        self._youtube_api_key = settings.YOUTUBE_API_KEY

    # ------------------------------------------------------------------
    # Web search — Google Custom Search Engine
    # ------------------------------------------------------------------

    def web_search(self, query: str, num_results: int = 10) -> List[SearchResult]:
        """
        Search the web using Google Custom Search Engine.

        Args:
            query:       Search string (sanitised before use).
            num_results: Max results (Google CSE hard-caps at 10 per request).

        Returns:
            List of SearchResult TypedDicts with source="google_cse".

        Raises:
            RuntimeError: On Google API errors.
        """
        clean_query = sanitize_search_query(query)
        try:
            service = build("customsearch", "v1", developerKey=self._google_api_key)
            response = (
                service.cse()
                .list(q=clean_query, cx=self._google_cse_id, num=min(num_results, 10))
                .execute()
            )
        except Exception as exc:
            raise RuntimeError(f"Google CSE request failed: {exc}") from exc

        return [
            SearchResult(
                title=item.get("title", "N/A"),
                url=item.get("link", ""),
                snippet=item.get("snippet"),
                source="google_cse",
            )
            for item in response.get("items", [])
        ]

    # ------------------------------------------------------------------
    # Video search — YouTube Data API v3
    # ------------------------------------------------------------------

    def video_search(self, query: str, max_results: int = 10) -> List[SearchResult]:
        """
        Search YouTube videos using the YouTube Data API.

        Args:
            query:       Search string (sanitised before use).
            max_results: Max video results to return.

        Returns:
            List of SearchResult TypedDicts with source="youtube".

        Raises:
            RuntimeError: On YouTube API errors.
        """
        clean_query = sanitize_search_query(query)
        try:
            youtube = build("youtube", "v3", developerKey=self._youtube_api_key)
            response = (
                youtube.search()
                .list(q=clean_query, part="snippet", type="video", maxResults=max_results)
                .execute()
            )
        except Exception as exc:
            raise RuntimeError(f"YouTube API request failed: {exc}") from exc

        results: List[SearchResult] = []
        for item in response.get("items", []):
            video_id = item["id"]["videoId"]
            snippet = item.get("snippet", {})
            results.append(
                SearchResult(
                    title=snippet.get("title", "N/A"),
                    url=f"https://www.youtube.com/watch?v={video_id}",
                    snippet=snippet.get("description"),
                    source="youtube",
                )
            )
        return results

    # ------------------------------------------------------------------
    # LangGraph node entry point
    # ------------------------------------------------------------------

    def run(self, state: dict) -> dict:
        """
        LangGraph-compatible node function.

        Reads 'search_query' and 'search_type' ("web" | "video") from state.
        Writes 'search_results' and 'search_error' back into the state dict.
        """
        query: str = state.get("search_query", "").strip()
        search_type: str = state.get("search_type", "web")

        if not query:
            state["search_results"] = []
            state["search_error"] = "No query provided to SearchAgent."
            return state

        try:
            if search_type == "video":
                state["search_results"] = self.video_search(query)
            else:
                state["search_results"] = self.web_search(query)
            state["search_error"] = None
        except RuntimeError as exc:
            state["search_results"] = []
            state["search_error"] = str(exc)

        return state
