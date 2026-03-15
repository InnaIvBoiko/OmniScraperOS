"""
app/ui/state.py
---------------
Reflex global application state.

All async actions communicate with the FastAPI backend running on port 8001.
State changes automatically trigger UI re-renders via Reflex's reactive model.
"""

from typing import List

import httpx
import reflex as rx

API_BASE = "http://localhost:8001/api"


# ---------------------------------------------------------------------------
# Data models (Reflex BaseModel — serialisable, used in foreach loops)
# ---------------------------------------------------------------------------


class Job(rx.Base):
    id: int = 0
    title: str = ""
    company: str = ""
    location: str = ""
    salary_range: str = ""
    post_date: str = ""
    source_url: str = ""
    status: str = "saved"


class Note(rx.Base):
    id: int = 0
    title: str = ""
    content: str = ""
    tags: str = ""
    linked_job_id: int = 0


class Todo(rx.Base):
    id: int = 0
    task: str = ""
    priority: str = "medium"
    deadline: str = ""
    is_completed: bool = False


class SearchResultItem(rx.Base):
    title: str = ""
    url: str = ""
    snippet: str = ""
    source: str = ""


class JobSearchResult(rx.Base):
    """Typed job search result — avoids dict serialisation issues in Reflex."""
    result_index: int = 0
    title: str = ""
    company: str = ""
    location: str = ""
    salary_range: str = ""
    post_date: str = ""
    source_url: str = ""


# ---------------------------------------------------------------------------
# Application state
# ---------------------------------------------------------------------------


class AppState(rx.State):
    """Single root state for the entire OmniScraper OS frontend."""

    # --- Navigation ---
    active_page: str = "dashboard"

    # --- Theme ---
    is_dark_mode: bool = True

    # --- Jobs ---
    jobs: List[Job] = []
    job_search_query: str = ""
    job_location: str = ""
    is_searching_jobs: bool = False
    job_search_results: List[JobSearchResult] = []

    # --- Notes ---
    notes: List[Note] = []
    new_note_title: str = ""
    new_note_content: str = ""
    new_note_tags: str = ""
    editing_note_id: int = -1
    editing_note_title: str = ""
    editing_note_content: str = ""
    editing_note_tags: str = ""

    # --- Todos ---
    todos: List[Todo] = []
    new_todo_task: str = ""
    new_todo_priority: str = "medium"
    todo_priority_filter: str = ""
    editing_todo_id: int = -1
    editing_todo_task: str = ""
    editing_todo_priority: str = "medium"

    @rx.var
    def filtered_todos(self) -> List[Todo]:
        """Uncompleted first, completed at bottom; optional priority filter."""
        items = self.todos
        if self.todo_priority_filter:
            items = [t for t in items if t.priority == self.todo_priority_filter]
        return sorted(items, key=lambda t: t.is_completed)

    @rx.var
    def active_todos(self) -> List[Todo]:
        """Only incomplete todos — for the dashboard panel."""
        return [t for t in self.todos if not t.is_completed]

    # --- Search ---
    search_query: str = ""
    search_type: str = "web"
    search_results: List[SearchResultItem] = []
    is_searching: bool = False

    # --- Toast / notification ---
    toast_message: str = ""

    # ======================================================================
    # Explicit setters (required by Reflex 0.8.9+)
    # ======================================================================

    def set_job_search_query(self, v: str): self.job_search_query = v
    def set_job_location(self, v: str): self.job_location = v
    def set_new_note_title(self, v: str): self.new_note_title = v
    def set_new_note_content(self, v: str): self.new_note_content = v
    def set_new_note_tags(self, v: str): self.new_note_tags = v
    def set_editing_note_title(self, v: str): self.editing_note_title = v
    def set_editing_note_content(self, v: str): self.editing_note_content = v
    def set_editing_note_tags(self, v: str): self.editing_note_tags = v
    def set_new_todo_task(self, v: str): self.new_todo_task = v
    def set_new_todo_priority(self, v: str): self.new_todo_priority = v
    def set_editing_todo_task(self, v: str): self.editing_todo_task = v
    def set_editing_todo_priority(self, v: str): self.editing_todo_priority = v
    def set_search_query(self, v: str): self.search_query = v
    def set_search_type(self, v: str): self.search_type = v

    # ======================================================================
    # Navigation
    # ======================================================================

    def navigate(self, page: str):
        """Switch the active page and load its data."""
        self.active_page = page

    def set_todo_filter(self, priority: str):
        """Toggle priority filter — click same priority again to clear."""
        self.todo_priority_filter = "" if self.todo_priority_filter == priority else priority

    # ======================================================================
    # Theme management
    # ======================================================================

    def toggle_theme(self):
        """Toggle between dark and light theme, persist to localStorage and update CSS."""
        self.is_dark_mode = not self.is_dark_mode
        mode = "dark" if self.is_dark_mode else "light"
        return rx.call_script(
            f"localStorage.setItem('omniscraper_theme', '{mode}');"
            f"document.documentElement.setAttribute('data-theme', '{mode}');"
        )

    def init_theme(self):
        """Read saved theme from localStorage on app load."""
        return rx.call_script(
            "localStorage.getItem('omniscraper_theme') || 'dark'",
            callback=AppState.apply_stored_theme,
        )

    def apply_stored_theme(self, value: str):
        self.is_dark_mode = value != "light"
        return rx.call_script(
            f"document.documentElement.setAttribute('data-theme', '{value}');"
        )

    # ======================================================================
    # Job actions
    # ======================================================================

    async def search_jobs(self):
        """Call the backend JobAgent endpoint and populate job_search_results."""
        if not self.job_search_query.strip():
            return
        self.is_searching_jobs = True
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.get(
                    f"{API_BASE}/jobs/search",
                    params={"query": self.job_search_query, "location": self.job_location},
                    timeout=30.0,
                )
                if resp.status_code == 200:
                    raw = resp.json()
                    self.job_search_results = [
                        JobSearchResult(
                            result_index=i,
                            title=job.get("title") or "",
                            company=job.get("company") or "",
                            location=job.get("location") or "",
                            salary_range=job.get("salary_range") or "",
                            post_date=job.get("post_date") or "",
                            source_url=job.get("source_url") or "",
                        )
                        for i, job in enumerate(raw)
                    ]
                else:
                    self.toast_message = f"Search error {resp.status_code}"
            except Exception as exc:
                self.toast_message = f"Connection error: {exc}"
        self.is_searching_jobs = False

    async def load_jobs(self):
        """Fetch all saved jobs from the backend."""
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.get(f"{API_BASE}/jobs/", timeout=10.0)
                if resp.status_code == 200:
                    self.jobs = [
                        Job(
                            id=j.get("id", 0),
                            title=j.get("title") or "",
                            company=j.get("company") or "",
                            location=j.get("location") or "",
                            salary_range=j.get("salary_range") or "",
                            post_date=j.get("post_date") or "",
                            source_url=j.get("source_url") or "",
                            status=j.get("status") or "saved",
                        )
                        for j in resp.json()
                    ]
            except Exception:
                pass

    async def delete_job(self, job_id: int):
        """Remove a saved job from the database."""
        async with httpx.AsyncClient() as client:
            try:
                await client.delete(f"{API_BASE}/jobs/{job_id}", timeout=10.0)
                await self.load_jobs()
            except Exception:
                pass

    async def save_job_by_index(self, index: int):
        """
        Persist a job-search result to the database by its index in job_search_results.
        Using an index avoids Reflex's limitation with passing full dicts to event handlers.
        """
        if index is None or index < 0 or index >= len(self.job_search_results):
            return
        job_data = self.job_search_results[index]
        async with httpx.AsyncClient() as client:
            try:
                payload = {
                    "title": job_data.title,
                    "company": job_data.company,
                    "location": job_data.location,
                    "salary_range": job_data.salary_range or None,
                    "post_date": job_data.post_date or None,
                    "source_url": job_data.source_url or None,
                }
                resp = await client.post(f"{API_BASE}/jobs/", json=payload, timeout=10.0)
                if resp.status_code == 200:
                    self.toast_message = "Job saved!"
                    await self.load_jobs()
            except Exception as exc:
                self.toast_message = f"Error saving job: {exc}"

    # ======================================================================
    # Note actions
    # ======================================================================

    async def load_notes(self):
        """Fetch all notes from the backend."""
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.get(f"{API_BASE}/notes/", timeout=10.0)
                if resp.status_code == 200:
                    self.notes = [
                        Note(
                            id=n.get("id", 0),
                            title=n.get("title") or "",
                            content=n.get("content") or "",
                            tags=n.get("tags") or "",
                            linked_job_id=n.get("linked_job_id") or 0,
                        )
                        for n in resp.json()
                    ]
            except Exception:
                pass

    async def create_note(self):
        """Submit a new note to the backend."""
        if not self.new_note_title.strip():
            return
        payload = {
            "title": self.new_note_title,
            "content": self.new_note_content,
            "tags": self.new_note_tags,
        }
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.post(f"{API_BASE}/notes/", json=payload, timeout=10.0)
                if resp.status_code == 200:
                    self.new_note_title = ""
                    self.new_note_content = ""
                    self.new_note_tags = ""
                    self.toast_message = "Note saved!"
                    await self.load_notes()
            except Exception as exc:
                self.toast_message = f"Error: {exc}"

    def start_edit_note(self, note_id: int):
        """Open inline editor for a note."""
        for n in self.notes:
            if n.id == note_id:
                self.editing_note_id = note_id
                self.editing_note_title = n.title
                self.editing_note_content = n.content
                self.editing_note_tags = n.tags
                break

    def cancel_edit_note(self):
        self.editing_note_id = -1

    async def save_edit_note(self):
        """PATCH the note and close editor."""
        if self.editing_note_id < 0:
            return
        payload = {
            "title": self.editing_note_title,
            "content": self.editing_note_content,
            "tags": self.editing_note_tags,
        }
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.patch(
                    f"{API_BASE}/notes/{self.editing_note_id}",
                    json=payload,
                    timeout=10.0,
                )
                if resp.status_code == 200:
                    self.editing_note_id = -1
                    await self.load_notes()
            except Exception as exc:
                self.toast_message = f"Error: {exc}"

    async def delete_note(self, note_id: int):
        """Delete a note."""
        async with httpx.AsyncClient() as client:
            try:
                await client.delete(f"{API_BASE}/notes/{note_id}", timeout=10.0)
                await self.load_notes()
            except Exception:
                pass

    # ======================================================================
    # Todo actions
    # ======================================================================

    async def load_todos(self):
        """Fetch all to-dos (including completed) from the backend."""
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.get(f"{API_BASE}/todos/", params={"include_completed": "true"}, timeout=10.0)
                if resp.status_code == 200:
                    self.todos = [
                        Todo(
                            id=t.get("id", 0),
                            task=t.get("task") or "",
                            priority=t.get("priority") or "medium",
                            deadline=t.get("deadline") or "",
                            is_completed=t.get("is_completed", False),
                        )
                        for t in resp.json()
                    ]
            except Exception:
                pass

    async def create_todo(self):
        """Submit a new to-do item to the backend."""
        if not self.new_todo_task.strip():
            return
        payload = {"task": self.new_todo_task, "priority": self.new_todo_priority}
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.post(f"{API_BASE}/todos/", json=payload, timeout=10.0)
                if resp.status_code == 200:
                    self.new_todo_task = ""
                    await self.load_todos()
            except Exception as exc:
                self.toast_message = f"Error: {exc}"

    async def complete_todo(self, todo_id: int):
        """Mark a to-do as complete."""
        async with httpx.AsyncClient() as client:
            try:
                await client.patch(f"{API_BASE}/todos/{todo_id}/complete", timeout=10.0)
                await self.load_todos()
            except Exception:
                pass

    async def delete_todo(self, todo_id: int):
        """Delete a to-do item."""
        async with httpx.AsyncClient() as client:
            try:
                await client.delete(f"{API_BASE}/todos/{todo_id}", timeout=10.0)
                await self.load_todos()
            except Exception:
                pass

    def start_edit_todo(self, todo_id: int):
        """Open inline editor for a todo."""
        for t in self.todos:
            if t.id == todo_id:
                self.editing_todo_id = todo_id
                self.editing_todo_task = t.task
                self.editing_todo_priority = t.priority
                break

    def cancel_edit_todo(self):
        self.editing_todo_id = -1

    async def save_edit_todo(self):
        """PATCH the todo and close editor."""
        if self.editing_todo_id < 0:
            return
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.patch(
                    f"{API_BASE}/todos/{self.editing_todo_id}",
                    json={"task": self.editing_todo_task, "priority": self.editing_todo_priority},
                    timeout=10.0,
                )
                if resp.status_code == 200:
                    self.editing_todo_id = -1
                    await self.load_todos()
            except Exception as exc:
                self.toast_message = f"Error: {exc}"

    # ======================================================================
    # Search actions
    # ======================================================================

    async def run_search(self):
        """Invoke the SearchAgent through the backend."""
        if not self.search_query.strip():
            return
        self.is_searching = True
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.get(
                    f"{API_BASE}/search/",
                    params={"query": self.search_query, "search_type": self.search_type},
                    timeout=20.0,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    self.search_results = [
                        SearchResultItem(**r) for r in data.get("results", [])
                    ]
                else:
                    self.toast_message = f"Search failed: {resp.status_code}"
            except Exception as exc:
                self.toast_message = f"Connection error: {exc}"
        self.is_searching = False
