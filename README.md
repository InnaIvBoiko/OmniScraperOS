# OmniScraper OS

> **AI-powered job search, web research & personal productivity platform.**
> Built with FastAPI · LangGraph · PostgreSQL · Reflex (Glassmorphism UI)

---

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Project Structure](#project-structure)
4. [Tech Stack](#tech-stack)
5. [Prerequisites](#prerequisites)
6. [Environment Variables](#environment-variables)
7. [Installation](#installation)
8. [Running the App](#running-the-app)
9. [API Reference](#api-reference)
10. [Running Tests](#running-tests)
11. [Security Notes](#security-notes)
12. [Design System](#design-system)

---

## Overview

OmniScraper OS is a full-stack productivity tool for job seekers and researchers. It combines:

- **Job search** via SerpApi (Google Jobs engine) — search, save, open, delete jobs
- **Web + video research** via Google Custom Search and YouTube Data API
- **Notes** — create, edit inline, delete, tag-based organisation
- **To-Do list** — 4-level priority (Low / Medium / High / Critical), inline edit, delete, priority filter, completed items sink to bottom
- **A glassmorphism UI** built with Reflex — dark/light mode toggle persisted in localStorage

All AI orchestration is handled by a **LangGraph** graph that routes tasks to the correct agent (Job, Search, or Manager) and returns structured results to the FastAPI backend.

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Reflex Frontend                       │
│   (Glassmorphism · Apple Dock Sidebar · Dark/Light mode) │
│                  http://localhost:3000                   │
└──────────────────────┬──────────────────────────────────┘
                       │ HTTP (port 8001)
┌──────────────────────▼──────────────────────────────────┐
│                   FastAPI Backend                        │
│         /api/jobs   /api/notes   /api/todos              │
│         /api/search             /health                  │
│                  http://localhost:8001                   │
└──────────────────────┬──────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────┐
│              LangGraph Orchestrator                      │
│                                                          │
│   ┌──────────┐  ┌──────────────┐  ┌───────────────┐     │
│   │ JobAgent │  │ SearchAgent  │  │ ManagerAgent  │     │
│   │ SerpApi  │  │ Google CSE + │  │ Todos + Notes │     │
│   │          │  │ YouTube API  │  │ (DB direct)   │     │
│   └──────────┘  └──────────────┘  └───────────────┘     │
└──────────────────────┬──────────────────────────────────┘
                       │ SQLAlchemy ORM
┌──────────────────────▼──────────────────────────────────┐
│              PostgreSQL Database                         │
│         jobs · notes · todos                             │
└─────────────────────────────────────────────────────────┘
```

---

## Project Structure

```
OmniScraperOS/
├── app/
│   ├── api/                   # FastAPI routers
│   │   ├── jobs.py            # Job CRUD + SerpApi search
│   │   ├── notes.py           # Notes CRUD
│   │   ├── todos.py           # To-Do CRUD (include_completed, priority filter)
│   │   └── search.py          # Web + YouTube search
│   ├── agents/                # LangGraph agents
│   │   ├── job_agent.py       # SerpApi Google Jobs
│   │   ├── search_agent.py    # Google CSE + YouTube
│   │   ├── manager_agent.py   # Todos + Notes logic
│   │   └── orchestrator.py    # LangGraph graph
│   ├── models/
│   │   ├── database.py        # SQLAlchemy ORM models
│   │   └── schemas.py         # Pydantic v2 schemas
│   ├── core/
│   │   ├── config.py          # Settings (pydantic-settings)
│   │   ├── database.py        # Engine, session, Base
│   │   └── security.py        # Key masking, sanitisation
│   └── ui/                    # Reflex frontend
│       ├── state.py           # Global reactive state + computed vars
│       ├── omniscraper.py     # App entry + root layout
│       ├── components/
│       │   ├── sidebar.py     # Apple Dock sidebar + dark/light toggle
│       │   ├── job_card.py    # Glassmorphic job card (open, delete)
│       │   ├── todo_item.py   # Priority todo row (edit, delete, complete)
│       │   └── theme_toggle.py # Sun/moon button for dashboard header
│       └── pages/
│           ├── dashboard.py   # Overview + stat cards + panels
│           ├── jobs.py        # Job search + saved jobs
│           ├── notes.py       # Notes grid (edit inline, delete)
│           ├── todos.py       # To-Do list (priority filter, edit, delete)
│           └── search_page.py # Web + video research
├── assets/
│   └── theme.css              # CSS variables for dark/light mode
├── omniscraper/
│   └── omniscraper.py         # Reflex entry point (re-exports app)
├── tests/
│   ├── conftest.py            # Fixtures (SQLite test DB)
│   ├── test_api_jobs.py
│   ├── test_api_notes.py
│   ├── test_api_todos.py
│   └── test_agents.py         # Agent + security utils
├── main.py                    # FastAPI app entry point
├── rxconfig.py                # Reflex configuration
├── .env.example               # Template — copy to .env
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend API | FastAPI + Uvicorn (port 8001) |
| AI Orchestration | LangGraph + LangChain |
| Job Search | SerpApi (Google Jobs engine) |
| Web Research | Google Custom Search API |
| Video Research | YouTube Data API v3 |
| Database | PostgreSQL + SQLAlchemy ORM |
| Validation | Pydantic v2 |
| Frontend | Reflex 0.8 (Python → React, port 3000) |
| Testing | PyTest + FastAPI TestClient |

---

## Prerequisites

- Python **3.11+**
- **PostgreSQL** running locally (or a hosted instance)
- API accounts for:
  - [SerpApi](https://serpapi.com/) — for Google Jobs
  - [Google Cloud Console](https://console.cloud.google.com/) — for Custom Search + YouTube
- `pip` or a virtual environment manager

### macOS PostgreSQL setup

```bash
brew install postgresql@16
brew services start postgresql@16
createdb omniscraper          # creates the DB as the current macOS user
```

### Linux / Docker

```bash
psql -U postgres -c "CREATE DATABASE omniscraper;"
```

---

## Environment Variables

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string |
| `SERPAPI_KEY` | Your SerpApi API key |
| `GOOGLE_API_KEY` | Google Cloud API key (CSE + YouTube) |
| `GOOGLE_CSE_ID` | Google Custom Search Engine ID (cx) |
| `YOUTUBE_API_KEY` | YouTube Data API v3 key |
| `SECRET_KEY` | Random hex string for app security |
| `ALLOWED_ORIGINS` | Comma-separated CORS allowed origins |

Example `DATABASE_URL` values:
```
# macOS (current user, no password)
DATABASE_URL=postgresql://yourname@localhost:5432/omniscraper

# Linux / Docker
DATABASE_URL=postgresql://postgres:password@localhost:5432/omniscraper
```

Generate a secret key:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

**Enable Google APIs in Cloud Console:**
1. Custom Search API → enable + create a Custom Search Engine at [cse.google.com](https://cse.google.com)
2. YouTube Data API v3 → enable in Cloud Console

---

## Installation

```bash
# 1. Clone the repository
git clone https://github.com/yourname/OmniScraperOS.git
cd OmniScraperOS

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your API keys and DB credentials

# 5. Create the PostgreSQL database (see Prerequisites above)
```

Tables are created automatically on first backend start.

---

## Running the App

Both services must run simultaneously. Use two terminal tabs or `nohup` for background execution.

### Backend (FastAPI) — port 8001

```bash
uvicorn main:app --reload --port 8001
```

API docs available at:
- Swagger UI: `http://localhost:8001/docs`
- ReDoc: `http://localhost:8001/redoc`
- Health check: `http://localhost:8001/health`

### Frontend (Reflex) — port 3000

```bash
reflex run --frontend-port 3000 --backend-port 8000
```

The Reflex UI starts on `http://localhost:3000`.

> **Note:** The Reflex WebSocket backend uses port 8000 internally. FastAPI runs on port **8001** to avoid conflicts.

### Background (both at once)

```bash
nohup uvicorn main:app --reload --port 8001 > api.log 2>&1 &
nohup reflex run --frontend-port 3000 --backend-port 8000 > reflex.log 2>&1 &
```

---

## API Reference

### Jobs

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/jobs/search?query=&location=` | Search jobs via SerpApi |
| `POST` | `/api/jobs/` | Save a job manually |
| `GET` | `/api/jobs/` | List saved jobs |
| `GET` | `/api/jobs/{id}` | Get a single job |
| `PATCH` | `/api/jobs/{id}` | Update job (e.g. mark applied) |
| `DELETE` | `/api/jobs/{id}` | Delete a saved job |

### Notes

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/notes/` | Create a note |
| `GET` | `/api/notes/` | List notes (filter by `tag`) |
| `GET` | `/api/notes/{id}` | Get a single note |
| `PATCH` | `/api/notes/{id}` | Update note (title, content, tags) |
| `DELETE` | `/api/notes/{id}` | Delete a note |

### To-Dos

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/todos/` | Create a to-do |
| `GET` | `/api/todos/` | List to-dos (incomplete only by default) |
| `GET` | `/api/todos/?include_completed=true` | List all to-dos including completed |
| `GET` | `/api/todos/?priority=high` | Filter by priority level |
| `GET` | `/api/todos/{id}` | Get a single to-do |
| `PATCH` | `/api/todos/{id}` | Update to-do (task, priority, deadline) |
| `PATCH` | `/api/todos/{id}/complete` | Mark as completed |
| `DELETE` | `/api/todos/{id}` | Delete a to-do |

### Search / Research

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/search/?query=&search_type=web` | Google CSE web search |
| `GET` | `/api/search/?query=&search_type=video` | YouTube video search |

---

## Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run a specific file
pytest tests/test_api_jobs.py -v

# Run with coverage report
pip install pytest-cov
pytest --cov=app --cov-report=term-missing
```

Tests use an **in-memory SQLite database** — no PostgreSQL required for the test suite. All external API calls (SerpApi, Google CSE, YouTube) are mocked.

---

## Security Notes

- **API keys** are loaded from `.env` via `pydantic-settings` and never hard-coded.
- **Key masking**: `app/core/security.mask_api_key()` ensures keys are never logged in full.
- **Input sanitisation**: All user-supplied strings pass through `sanitize_input()` (HTML escaping, null byte removal) and `sanitize_search_query()` (injection char stripping) before use.
- **CORS**: Restricted to the origins listed in `ALLOWED_ORIGINS`. Narrow this to your production domain before deployment.
- **SQL injection**: Prevented by SQLAlchemy's parameterised queries — raw SQL is never used.

---

## Design System

The UI follows a **Glassmorphism + Material Design 3** hybrid with full dark/light mode support.

### Dark mode (default)

| Design Token | Value |
|---|---|
| Background | Deep space gradient `#0a0a14 → #1a1040` |
| Glass surface | `rgba(255,255,255, 0.05–0.09)` + `backdrop-filter: blur(16–24px)` |
| Primary accent | Indigo `#6366f1` → Purple `#a855f7` gradient |
| Text primary | `#ffffff` |
| Text secondary | `rgba(255,255,255, 0.62)` |

### Light mode

| Design Token | Value |
|---|---|
| Background | Soft lavender gradient `#f0f0ff → #d8d0ff` |
| Glass surface | `rgba(255,255,255, 0.70)` |
| Text primary | `#1a1040` |
| Text secondary | `rgba(26,16,64, 0.72)` |

Toggle with the **sun/moon icon** in the sidebar. Choice is persisted in `localStorage`.

### Common tokens

| Token | Value |
|---|---|
| Success | Emerald `#34d399` |
| Warning | Amber `#f59e0b` |
| Danger | Red `#ef4444` |
| Typography | Inter (300–900 weights) |
| Border radius | 12–22 px (Apple-style) |
| Sidebar | Fixed 72 px · Apple Dock · icon tooltips |

### Priority colour coding

| Level | Colour |
|---|---|
| Low | Green `#86efac` |
| Medium | Amber `#fde68a` |
| High | Orange `#fdba74` |
| Critical | Red `#fca5a5` |
