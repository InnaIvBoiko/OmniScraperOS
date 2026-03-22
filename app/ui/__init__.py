"""
app.ui package
--------------
Reflex frontend components and state management for OmniScraper OS.

This package implements the user interface using Reflex, a Python-to-React
framework that enables building web UIs with pure Python.

Structure:
- omniscraper.py: Main app definition and root layout
- state.py: Global reactive state management with computed properties
- components/: Reusable UI components (sidebar, cards, toggles, etc.)
- pages/: Full page components for different app sections

Design system:
- Glassmorphism visual style with backdrop blur effects
- Apple Dock-inspired sidebar navigation
- Material Design 3 color tokens and spacing
- Dark/light theme support with localStorage persistence
- Responsive design with mobile-first approach

State architecture:
Uses Reflex's reactive state pattern where UI automatically re-renders
when state changes. API calls are made via httpx to the FastAPI backend
on port 8001, with results updating the global AppState.

Component patterns:
- Atomic design methodology (atoms → molecules → organisms)
- Event-driven interactions via on_click handlers
- Conditional rendering with rx.cond() for dynamic UI
- State-derived computed properties for filtered/sorted data
"""