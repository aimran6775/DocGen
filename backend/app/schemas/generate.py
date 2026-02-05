"""
Generation Schemas

Pydantic models for document generation operations.
"""
from typing import List, Dict, Any, Optional, Literal
from pydantic import BaseModel


class GenerateRequest(BaseModel):
    """Schema for generation request."""
    row_indices: Optional[List[int]] = None  # Optional subset of rows
    output_format: Literal["pdf", "docx"] = "pdf"  # Output format, default PDF


class PreviewDocument(BaseModel):
    """Schema for a preview document."""
    row_index: int
    filename: str
    download_url: str
    populated_fields: List[str] = []
    missing_fields: List[str] = []


class PreviewResponse(BaseModel):
    """Schema for preview response."""
    job_id: str
    preview_count: int
    documents: List[Dict[str, Any]]


class GenerateResponse(BaseModel):
    """Schema for generation response."""
    job_id: str
    task_id: str
    status: str
    total_documents: int
    message: str
