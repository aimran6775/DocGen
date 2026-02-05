"""
Validation Result Model

Represents validation results for a job (structural and semantic).
"""
import uuid
from enum import Enum
from sqlalchemy import Column, String, Integer, Boolean, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.models.base import Base, JSONB


class ValidationPhase(str, Enum):
    """Validation phase enumeration."""
    STRUCTURAL = "structural"
    SEMANTIC = "semantic"


class ValidationSeverity(str, Enum):
    """Validation severity enumeration."""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class ValidationResult(Base):
    """
    ValidationResult model for storing validation outcomes.
    
    Supports both structural and semantic validation phases.
    """
    
    __tablename__ = "validation_results"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    job_id = Column(String(36), ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    
    # Validation phase
    phase = Column(SQLEnum(ValidationPhase), nullable=False)
    
    # Results
    is_valid = Column(Boolean, default=True)
    
    # Errors and warnings
    # Format: [{"code": "MISSING_COLUMN", "message": "...", "field": "...", "severity": "error"}]
    errors = Column(JSONB, default=list)
    warnings = Column(JSONB, default=list)
    info = Column(JSONB, default=list)
    
    # Counts
    error_count = Column(Integer, default=0)
    warning_count = Column(Integer, default=0)
    info_count = Column(Integer, default=0)
    
    # AI validation metadata
    ai_validated = Column(Boolean, default=False)
    ai_tokens_used = Column(Integer, default=0)
    
    # Relationship
    job = relationship("Job", back_populates="validation_results")
    
    def __repr__(self) -> str:
        return f"<ValidationResult(id={self.id}, phase={self.phase}, valid={self.is_valid})>"
