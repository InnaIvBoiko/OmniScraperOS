"""
app.agents package
------------------
LangGraph AI agents for OmniScraper OS orchestration.

This package implements the AI orchestration layer using LangGraph
to route requests to specialized agents based on the task type.

Modules:
- orchestrator.py: Main LangGraph routing logic
- job_agent.py: SerpApi integration for job searches
- search_agent.py: Google Custom Search and YouTube API integration
- manager_agent.py: Database CRUD operations for todos and notes

Architecture:
The orchestrator uses a conditional entry point that routes to the
appropriate agent based on the 'active_agent' field in the state.
Each agent implements a run(state) -> state pattern for LangGraph compatibility.

All external API calls are handled by the agents with proper error
handling, input sanitization, and result normalization.
"""