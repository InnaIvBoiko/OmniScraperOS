"""
app/api/todos.py
----------------
FastAPI router for To-Do CRUD operations.

Priority levels: low | medium | high | critical

Endpoints:
  POST   /api/todos/              — create a to-do
  GET    /api/todos/              — list to-dos (optional priority / completion filter)
  GET    /api/todos/{id}          — get a single to-do
  PATCH  /api/todos/{id}          — update task fields
  PATCH  /api/todos/{id}/complete — mark as completed
  DELETE /api/todos/{id}          — delete a to-do
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.database import Priority, Todo
from app.models.schemas import TodoCreate, TodoResponse, TodoUpdate

router = APIRouter(prefix="/todos", tags=["Todos"])


@router.post("/", response_model=TodoResponse)
def create_todo(payload: TodoCreate, db: Session = Depends(get_db)):
    """Create a new To-Do item with a priority level and optional deadline."""
    todo = Todo(**payload.model_dump())
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo


@router.get("/", response_model=List[TodoResponse])
def list_todos(
    include_completed: bool = Query(False, description="Include completed items"),
    priority: Optional[Priority] = Query(None, description="Filter by priority level"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """
    List To-Do items.
    By default returns only incomplete items, ordered critical → high → medium → low.
    """
    query = db.query(Todo)
    if not include_completed:
        query = query.filter(Todo.is_completed == False)  # noqa: E712
    if priority:
        query = query.filter(Todo.priority == priority)
    return query.offset(skip).limit(limit).all()


@router.get("/{todo_id}", response_model=TodoResponse)
def get_todo(todo_id: int, db: Session = Depends(get_db)):
    """Retrieve a single To-Do item by ID."""
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    return todo


@router.patch("/{todo_id}", response_model=TodoResponse)
def update_todo(todo_id: int, payload: TodoUpdate, db: Session = Depends(get_db)):
    """Partially update a To-Do item (task text, priority, deadline, or completion)."""
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(todo, field, value)

    db.commit()
    db.refresh(todo)
    return todo


@router.patch("/{todo_id}/complete", response_model=TodoResponse)
def complete_todo(todo_id: int, db: Session = Depends(get_db)):
    """Convenience endpoint — mark a To-Do as completed without a full PATCH body."""
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    todo.is_completed = True
    db.commit()
    db.refresh(todo)
    return todo


@router.delete("/{todo_id}", status_code=204)
def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    """Delete a To-Do item by ID."""
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")
    db.delete(todo)
    db.commit()
