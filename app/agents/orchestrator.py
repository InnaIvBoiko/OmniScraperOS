"""
app/agents/orchestrator.py
--------------------------
LangGraph orchestration graph for OmniScraper OS.

Graph topology:
  conditional_entry_point
      │
      ├── "job_agent"     → JobAgent.run()    → END
      ├── "search_agent"  → SearchAgent.run() → END
      └── "manager_agent" → ManagerAgent.run()→ END

State is a flat TypedDict. Each agent reads its own keys and writes results
back into the same dict before passing control to END.
"""

from typing import Any, Dict, List, Optional

from langgraph.graph import END, StateGraph

from app.agents.job_agent import JobAgent
from app.agents.manager_agent import ManagerAgent
from app.agents.search_agent import SearchAgent

# ---------------------------------------------------------------------------
# Shared state schema
# ---------------------------------------------------------------------------

# Using a plain dict annotation here (TypedDict-compatible) so LangGraph
# does not enforce strict key presence on every invocation.
OmniScraperState = Dict[str, Any]

# ---------------------------------------------------------------------------
# Singleton agent instances (instantiated once at module load)
# ---------------------------------------------------------------------------

_job_agent = JobAgent()
_search_agent = SearchAgent()
_manager_agent = ManagerAgent()

# ---------------------------------------------------------------------------
# Node wrapper functions (LangGraph expects plain callables)
# ---------------------------------------------------------------------------


def job_node(state: OmniScraperState) -> OmniScraperState:
    """Delegate execution to the JobAgent."""
    return _job_agent.run(state)


def search_node(state: OmniScraperState) -> OmniScraperState:
    """Delegate execution to the SearchAgent."""
    return _search_agent.run(state)


def manager_node(state: OmniScraperState) -> OmniScraperState:
    """Delegate execution to the ManagerAgent."""
    return _manager_agent.run(state)


# ---------------------------------------------------------------------------
# Router — conditional entry point
# ---------------------------------------------------------------------------


def router(state: OmniScraperState) -> str:
    """
    Inspect state["active_agent"] and return the name of the next node.
    Falls back to END if the value is unrecognised.
    """
    agent = state.get("active_agent", "")
    routing_map = {
        "job": "job_agent",
        "search": "search_agent",
        "manager": "manager_agent",
    }
    return routing_map.get(agent, END)


# ---------------------------------------------------------------------------
# Graph construction
# ---------------------------------------------------------------------------


def build_graph():
    """
    Construct, compile, and return the OmniScraper LangGraph.

    Returns a compiled CompiledGraph that can be called via .invoke(state).
    """
    graph = StateGraph(OmniScraperState)

    # Register nodes
    graph.add_node("job_agent", job_node)
    graph.add_node("search_agent", search_node)
    graph.add_node("manager_agent", manager_node)

    # Conditional entry point — routes based on active_agent value
    graph.set_conditional_entry_point(
        router,
        {
            "job_agent": "job_agent",
            "search_agent": "search_agent",
            "manager_agent": "manager_agent",
            END: END,
        },
    )

    # Every agent node exits to END after completing its task
    graph.add_edge("job_agent", END)
    graph.add_edge("search_agent", END)
    graph.add_edge("manager_agent", END)

    return graph.compile()


# ---------------------------------------------------------------------------
# Module-level compiled graph — import this in API routes
# ---------------------------------------------------------------------------

omni_graph = build_graph()
