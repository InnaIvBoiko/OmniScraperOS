"""
app/models/schemas.py
----------------------
Pydantic v2 schemas for request validation and response serialisation.
Each entity has three schema variants:
  - Base     : shared fields
  - Create   : fields accepted on POST
  - Update   : all-optional fields accepted on PATCH
  - Response : full shape returned to the client (includes DB-generated fields)
"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from app.models.database import JobStatus, Priority


# =============================================================================
# Job Schemas
# =============================================================================

class JobBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    company: str = Field(..., min_length=1, max_length=255)
    location: Optional[str] = Field(None, max_length=255)
    salary_range: Optional[str] = Field(None, max_length=100)
    post_date: Optional[str] = Field(None, max_length=100)
    source_url: Optional[str] = None


class JobCreate(JobBase):
    pass


class JobUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=255)
    company: Optional[str] = Field(None, max_length=255)
    location: Optional[str] = Field(None, max_length=255)
    salary_range: Optional[str] = Field(None, max_length=100)
    status: Optional[JobStatus] = None


class JobResponse(JobBase):
    id: int
    status: JobStatus
    created_at: datetime

    model_config = {"from_attributes": True}


# =============================================================================
# Note Schemas
# =============================================================================

class NoteBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    content: Optional[str] = None
    tags: Optional[str] = Field(None, max_length=500)
    linked_job_id: Optional[int] = None


class NoteCreate(NoteBase):
    pass


class NoteUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=255)
    content: Optional[str] = None
    tags: Optional[str] = Field(None, max_length=500)


class NoteResponse(NoteBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


# =============================================================================
# Todo Schemas
# =============================================================================

class TodoBase(BaseModel):
    task: str = Field(..., min_length=1)
    priority: Priority = Priority.medium
    deadline: Optional[datetime] = None


class TodoCreate(TodoBase):
    pass


class TodoUpdate(BaseModel):
    task: Optional[str] = Field(None, min_length=1)
    priority: Optional[Priority] = None
    deadline: Optional[datetime] = None
    is_completed: Optional[bool] = None


class TodoResponse(TodoBase):
    id: int
    is_completed: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# =============================================================================
# Search Schemas
# =============================================================================

class SearchResult(BaseModel):
    title: str
    url: str
    snippet: Optional[str] = None
    source: str  # "google_cse" | "youtube"


class SearchResponse(BaseModel):
    query: str
    results: List[SearchResult]
    total: int
