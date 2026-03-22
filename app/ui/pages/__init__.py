"""
app.ui.pages package
--------------------
Full page components for different sections of OmniScraper OS.

This package contains the main page-level components that make up
the different views in the application.

Pages:
- dashboard.py: Overview page with stats and recent items
- jobs.py: Job search interface and saved jobs management
- notes.py: Note-taking interface with tagging and inline editing
- todos.py: Todo list with priority levels and filtering
- search_page.py: Web and video research interface

Page patterns:
- Each page is a complete, self-contained Reflex component
- Pages are mounted when AppState.active_page matches their identifier
- Data loading happens on page mount via on_mount handlers
- State management is handled through the global AppState class

Navigation:
Pages are switched via the sidebar navigation which updates
AppState.active_page, triggering conditional rendering in
the main layout component.

All pages follow consistent layouts with proper spacing,
typography hierarchy, and responsive behavior.
"""