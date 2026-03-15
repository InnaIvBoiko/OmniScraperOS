"""
app/api/notes.py
----------------
FastAPI router for Note CRUD operations.

Endpoints:
  POST   /api/notes/       — create a note
  GET    /api/notes/       — list notes (optional tag / job filter)
  GET    /api/notes/{id}   — get a single note
  PATCH  /api/notes/{id}   — update note fields
  DELETE /api/notes/{id}   — delete a note
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.database import Note
from app.models.schemas import NoteCreate, NoteResponse, NoteUpdate

router = APIRouter(prefix="/notes", tags=["Notes"])


@router.post("/", response_model=NoteResponse)
def create_note(payload: NoteCreate, db: Session = Depends(get_db)):
    """Create a new note, optionally linked to a saved job."""
    note = Note(**payload.model_dump())
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@router.get("/", response_model=List[NoteResponse])
def list_notes(
    tag: Optional[str] = Query(None, max_length=100, description="Filter by tag substring"),
    linked_job_id: Optional[int] = Query(None, description="Filter by linked job ID"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """List notes with optional tag and job filters, ordered newest-first."""
    query = db.query(Note)
    if tag:
        query = query.filter(Note.tags.contains(tag))
    if linked_job_id is not None:
        query = query.filter(Note.linked_job_id == linked_job_id)
    return query.order_by(Note.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/{note_id}", response_model=NoteResponse)
def get_note(note_id: int, db: Session = Depends(get_db)):
    """Retrieve a single note by its ID."""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return note


@router.patch("/{note_id}", response_model=NoteResponse)
def update_note(note_id: int, payload: NoteUpdate, db: Session = Depends(get_db)):
    """Partially update a note's title, content, or tags."""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(note, field, value)

    db.commit()
    db.refresh(note)
    return note


@router.delete("/{note_id}", status_code=204)
def delete_note(note_id: int, db: Session = Depends(get_db)):
    """Delete a note by ID."""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    db.delete(note)
    db.commit()
