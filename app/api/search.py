"""
app/api/search.py
-----------------
FastAPI router for the SearchAgent.

Endpoints:
  GET /api/search/?query=...&search_type=web|video
"""

from fastapi import APIRouter, HTTPException, Query

from app.agents.orchestrator import omni_graph
from app.core.security import sanitize_search_query
from app.models.schemas import SearchResponse, SearchResult

router = APIRouter(prefix="/search", tags=["Search"])


@router.get("/", response_model=SearchResponse)
async def search(
    query: str = Query(..., min_length=1, max_length=500, description="Search query"),
    search_type: str = Query(
        "web",
        pattern="^(web|video)$",
        description="'web' for Google CSE, 'video' for YouTube",
    ),
):
    """
    Invoke the SearchAgent via the LangGraph orchestrator.

    - search_type=web   → Google Custom Search Engine results
    - search_type=video → YouTube Data API video results
    """
    clean_query = sanitize_search_query(query)

    result = omni_graph.invoke(
        {
            "active_agent": "search",
            "search_query": clean_query,
            "search_type": search_type,
        }
    )

    if result.get("search_error"):
        raise HTTPException(status_code=502, detail=result["search_error"])

    raw_results = result.get("search_results", [])

    return SearchResponse(
        query=clean_query,
        results=[SearchResult(**r) for r in raw_results],
        total=len(raw_results),
    )
