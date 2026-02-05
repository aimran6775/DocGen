"""
Upload Schemas

Pydantic models for file upload operations.
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, ConfigDict


class UploadResponse(BaseModel):
    """Base schema for upload response."""
    id: str
    filename: str
    original_filename: str
    file_size: int


class PlaceholderInfo(BaseModel):
    """Schema for placeholder information."""
    name: str
    location: str  # paragraph, table, header, footer
    count: int = 1


class TemplateResponse(BaseModel):
    """Schema for template upload response."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    job_id: str
    filename: str
    original_filename: str
    file_size: int
    mime_type: Optional[str] = None
    placeholders: List[Dict[str, Any]] = []
    placeholder_count: int = 0
    created_at: datetime


class ColumnInfo(BaseModel):
    """Schema for column information."""
    name: str
    normalized: str
    type: str  # string, number, date, boolean
    sample: Optional[str] = None
    null_count: int = 0


class ExcelResponse(BaseModel):
    """Schema for Excel upload response."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    job_id: str
    filename: str
    original_filename: str
    file_size: int
    mime_type: Optional[str] = None
    sheet_name: Optional[str] = None
    sheet_count: int = 1
    columns: List[Dict[str, Any]] = []
    column_count: int = 0
    row_count: int = 0
    created_at: datetime
