"""
Job Schemas

Pydantic models for job API operations.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict
from app.models.job import JobStatus


class JobCreate(BaseModel):
    """Schema for creating a new job."""
    pass  # No input required for job creation


class JobResponse(BaseModel):
    """Schema for job response."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    status: JobStatus
    current_step: Optional[str] = None
    progress_percent: int = 0
    error_message: Optional[str] = None
    error_code: Optional[str] = None
    total_rows: int = 0
    processed_rows: int = 0
    successful_docs: int = 0
    failed_docs: int = 0
    created_at: datetime
    updated_at: datetime


class JobListResponse(BaseModel):
    """Schema for job list response."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    status: JobStatus
    current_step: Optional[str] = None
    progress_percent: int = 0
    total_rows: int = 0
    created_at: datetime


class JobStatusUpdate(BaseModel):
    """Schema for job status polling response."""
    id: str
    status: JobStatus
    current_step: Optional[str] = None
    progress_percent: int = 0
    error_message: Optional[str] = None
    processed_rows: int = 0
    total_rows: int = 0
