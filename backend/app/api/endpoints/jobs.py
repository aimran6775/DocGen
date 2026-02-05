"""
Jobs API Endpoints

Manage document generation jobs.
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import structlog

from app.db.session import get_db
from app.models import Job, JobStatus
from app.schemas.job import JobCreate, JobResponse, JobListResponse, JobStatusUpdate

router = APIRouter()
logger = structlog.get_logger()


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    db: AsyncSession = Depends(get_db),
) -> Job:
    """
    Create a new document generation job.
    
    Returns a new job with PENDING status.
    """
    job = Job(status=JobStatus.PENDING)
    db.add(job)
    await db.commit()
    await db.refresh(job)
    
    logger.info("Job created", job_id=str(job.id))
    return job


@router.get("", response_model=List[JobListResponse])
async def list_jobs(
    skip: int = 0,
    limit: int = 20,
    status: Optional[JobStatus] = None,
    db: AsyncSession = Depends(get_db),
) -> List[Job]:
    """
    List all jobs with optional filtering.
    """
    query = select(Job).order_by(Job.created_at.desc())
    
    if status:
        query = query.where(Job.status == status)
    
    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    jobs = result.scalars().all()
    
    return jobs


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: str,
    db: AsyncSession = Depends(get_db),
) -> Job:
    """
    Get a specific job by ID.
    """
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job not found: {job_id}",
        )
    
    return job


@router.get("/{job_id}/status", response_model=JobStatusUpdate)
async def get_job_status(
    job_id: str,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Get job status and progress.
    
    Lightweight endpoint for polling.
    """
    result = await db.execute(
        select(
            Job.id,
            Job.status,
            Job.current_step,
            Job.progress_percent,
            Job.error_message,
            Job.processed_rows,
            Job.total_rows,
        ).where(Job.id == job_id)
    )
    row = result.one_or_none()
    
    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job not found: {job_id}",
        )
    
    return {
        "id": row.id,
        "status": row.status,
        "current_step": row.current_step,
        "progress_percent": row.progress_percent,
        "error_message": row.error_message,
        "processed_rows": row.processed_rows,
        "total_rows": row.total_rows,
    }


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_job(
    job_id: str,
    db: AsyncSession = Depends(get_db),
) -> None:
    """
    Delete a job and all associated data.
    """
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job not found: {job_id}",
        )
    
    await db.delete(job)
    await db.commit()
    
    logger.info("Job deleted", job_id=str(job_id))


@router.post("/{job_id}/cancel", response_model=JobResponse)
async def cancel_job(
    job_id: str,
    db: AsyncSession = Depends(get_db),
) -> Job:
    """
    Cancel a running job.
    """
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job not found: {job_id}",
        )
    
    if job.status in [JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.CANCELLED]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel job with status: {job.status}",
        )
    
    job.status = JobStatus.CANCELLED
    await db.commit()
    await db.refresh(job)
    
    logger.info("Job cancelled", job_id=str(job_id))
    return job
