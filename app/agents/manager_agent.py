"""
app/agents/manager_agent.py
---------------------------
ManagerAgent — handles CRUD operations and business logic for Todos and Notes.

Unlike JobAgent/SearchAgent (which call external APIs), ManagerAgent works
directly with the PostgreSQL database via SQLAlchemy sessions.

LangGraph node contract:
  Reads  : state["manager_action"]
  Writes : state["manager_result"] (str)
"""

from datetime import datetime
from typing import List, Optional

from sqlalchemy import asc, desc
from sqlalchemy.orm import Session

from app.core.security import sanitize_input
from app.models.database import Note, Priority, Todo


class ManagerAgent:
    """
    Agent responsible for managing the To-Do list and Notes.

    The agent methods are also called directly by FastAPI route handlers,
    so they accept a SQLAlchemy Session rather than relying on a global connection.
    """

    # ======================================================================
    # To-Do management
    # ======================================================================

    def create_todo(
        self,
        db: Session,
        task: str,
        priority: Priority = Priority.medium,
        deadline: Optional[datetime] = None,
    ) -> Todo:
        """Create and persist a new To-Do item."""
        todo = Todo(
            task=sanitize_input(task),
            priority=priority,
            deadline=deadline,
        )
        db.add(todo)
        db.commit()
        db.refresh(todo)
        return todo

    def get_todos(
        self,
        db: Session,
        include_completed: bool = False,
        priority_filter: Optional[Priority] = None,
    ) -> List[Todo]:
        """
        Retrieve To-Do items.

        Order: critical → high → medium → low, then by nearest deadline first.
        """
        # Map priority strings to sort weights so SQLAlchemy can order them.
        from sqlalchemy import case

        priority_order = case(
            (Todo.priority == Priority.critical, 0),
            (Todo.priority == Priority.high, 1),
            (Todo.priority == Priority.medium, 2),
            (Todo.priority == Priority.low, 3),
            else_=4,
        )

        query = db.query(Todo)
        if not include_completed:
            query = query.filter(Todo.is_completed == False)  # noqa: E712
        if priority_filter:
            query = query.filter(Todo.priority == priority_filter)

        return query.order_by(priority_order, asc(Todo.deadline)).all()

    def complete_todo(self, db: Session, todo_id: int) -> Optional[Todo]:
        """Mark a To-Do item as completed. Returns None if not found."""
        todo = db.query(Todo).filter(Todo.id == todo_id).first()
        if todo:
            todo.is_completed = True
            db.commit()
            db.refresh(todo)
        return todo

    def delete_todo(self, db: Session, todo_id: int) -> bool:
        """Delete a To-Do item. Returns True on success, False if not found."""
        todo = db.query(Todo).filter(Todo.id == todo_id).first()
        if not todo:
            return False
        db.delete(todo)
        db.commit()
        return True

    # ======================================================================
    # Notes management
    # ======================================================================

    def create_note(
        self,
        db: Session,
        title: str,
        content: str = "",
        tags: str = "",
        linked_job_id: Optional[int] = None,
    ) -> Note:
        """Create and persist a new Note, optionally linked to a Job."""
        note = Note(
            title=sanitize_input(title),
            content=sanitize_input(content),
            tags=sanitize_input(tags),
            linked_job_id=linked_job_id,
        )
        db.add(note)
        db.commit()
        db.refresh(note)
        return note

    def get_notes(
        self,
        db: Session,
        tag_filter: Optional[str] = None,
        linked_job_id: Optional[int] = None,
    ) -> List[Note]:
        """Retrieve notes, optionally filtered by tag substring or linked job."""
        query = db.query(Note)
        if tag_filter:
            query = query.filter(Note.tags.contains(sanitize_input(tag_filter)))
        if linked_job_id is not None:
            query = query.filter(Note.linked_job_id == linked_job_id)
        return query.order_by(desc(Note.created_at)).all()

    # ======================================================================
    # LangGraph node entry point
    # ======================================================================

    def run(self, state: dict) -> dict:
        """
        LangGraph-compatible node function.

        Reads 'manager_action' from state and records the delegated action.
        Actual DB operations are performed by calling the typed methods above
        directly from FastAPI routes (they need a live db Session).
        """
        action: str = state.get("manager_action", "unknown")
        state["manager_result"] = f"ManagerAgent acknowledged action: '{action}'"
        return state
