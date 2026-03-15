"""
app/api/jobs.py
---------------
FastAPI router for Job operations.

Endpoints:
  GET    /api/jobs/search   — trigger JobAgent (SerpApi)
  POST   /api/jobs/         — save a job manually
  GET    /api/jobs/         — list saved jobs (with optional status filter)
  GET    /api/jobs/{id}     — get a single job
  PATCH  /api/jobs/{id}     — update job fields / status
  DELETE /api/jobs/{id}     — remove a saved job
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.agents.orchestrator import omni_graph
from app.core.database import get_db
from app.core.security import sanitize_search_query
from app.models.database import Job, JobStatus
from app.models.schemas import JobCreate, JobResponse, JobUpdate

router = APIRouter(prefix="/jobs", tags=["Jobs"])


@router.get("/search", response_model=List[dict])
async def search_jobs(
    query: str = Query(..., min_length=1, max_length=500, description="Job title or keyword"),
    location: str = Query("", max_length=200, description="Optional location filter"),
):
    """
    Invoke the JobAgent via the LangGraph orchestrator.
    Returns raw job results from SerpApi (not yet persisted to the DB).
    """
    clean_query = sanitize_search_query(query)
    clean_location = sanitize_search_query(location)

    result = omni_graph.invoke(
        {
            "active_agent": "job",
            "job_query": clean_query,
            "job_location": clean_location,
        }
    )

    if result.get("job_error"):
        raise HTTPException(status_code=502, detail=result["job_error"])

    return result.get("job_results", [])


@router.post("/", response_model=JobResponse)
def create_job(payload: JobCreate, db: Session = Depends(get_db)):
    """Manually save a job listing to the database."""
    job = Job(**payload.model_dump())
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


@router.get("/", response_model=List[JobResponse])
def list_jobs(
    status: Optional[JobStatus] = Query(None, description="Filter by job status"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """List all saved jobs with optional status filter and pagination."""
    query = db.query(Job)
    if status:
        query = query.filter(Job.status == status)
    return query.order_by(Job.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: int, db: Session = Depends(get_db)):
    """Retrieve a single saved job by its ID."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.patch("/{job_id}", response_model=JobResponse)
def update_job(job_id: int, payload: JobUpdate, db: Session = Depends(get_db)):
    """Update editable fields on a saved job (e.g. mark as 'applied')."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(job, field, value)

    db.commit()
    db.refresh(job)
    return job


@router.delete("/{job_id}", status_code=204)
def delete_job(job_id: int, db: Session = Depends(get_db)):
    """Delete a saved job by ID. Associated notes will have their FK set to NULL."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    db.delete(job)
    db.commit()
