"""
app.ui.components package
-------------------------
Reusable UI components for OmniScraper OS.

This package contains atomic and molecular components following
the atomic design methodology for consistent, reusable UI elements.

Components:
- sidebar.py: Apple Dock-style fixed navigation sidebar
- job_card.py: Glassmorphic job listing cards with actions
- todo_item.py: Interactive todo items with priority indicators
- theme_toggle.py: Dark/light mode toggle button

Design principles:
- Single responsibility: Each component has one clear purpose
- Composition over inheritance: Components compose to build pages
- State integration: Components react to AppState changes
- Accessibility: Proper ARIA labels and keyboard navigation
- Consistency: Shared style tokens and design patterns

All components are implemented as pure functions returning rx.Component
and accept minimal props to maintain simplicity and testability.
"""