"""
Validation Schemas

Pydantic models for validation operations.
"""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class ValidationError(BaseModel):
    """Schema for a validation error."""
    code: str
    message: str
    field: Optional[str] = None
    severity: str = "error"  # error, warning, info


class ValidationRequest(BaseModel):
    """Schema for validation request."""
    run_semantic: bool = True


class ValidationPhaseResult(BaseModel):
    """Schema for a single validation phase result."""
    is_valid: bool
    errors: List[Dict[str, Any]] = []
    warnings: List[Dict[str, Any]] = []


class ValidationResponse(BaseModel):
    """Schema for validation response."""
    job_id: str
    is_valid: bool
    structural: Optional[ValidationPhaseResult] = None
    semantic: Optional[ValidationPhaseResult] = None
