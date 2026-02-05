"""
Mapping Schemas

Pydantic models for mapping operations.
"""
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, ConfigDict


class MappingEntry(BaseModel):
    """Schema for a single mapping entry."""
    column: Optional[str] = None
    confidence: float = 0.0
    method: str = "manual"  # exact, fuzzy, ai, manual


class AutoMappingRequest(BaseModel):
    """Schema for auto-mapping request."""
    use_ai: bool = True


class MappingUpdate(BaseModel):
    """Schema for updating mappings."""
    mapping_json: Dict[str, Dict[str, Any]]


class MappingResponse(BaseModel):
    """Schema for mapping response."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    job_id: str
    mapping_json: Dict[str, Any] = {}
    confidence_scores: Dict[str, float] = {}
    average_confidence: int = 0
    total_placeholders: int = 0
    mapped_count: int = 0
    unmapped_count: int = 0
    is_manual_override: bool = False
    override_count: int = 0
    ai_assisted: bool = False
    ai_tokens_used: int = 0
    created_at: datetime
    updated_at: datetime
