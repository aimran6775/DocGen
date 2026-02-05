"""
Job Model

Represents a document generation job with all associated data.
"""
import uuid
from enum import Enum
from sqlalchemy import Column, String, Integer, Text, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.models.base import Base


class JobStatus(str, Enum):
    """Job status enumeration."""
    PENDING = "pending"
    UPLOADING = "uploading"
    PARSING = "parsing"
    MAPPING = "mapping"
    VALIDATING = "validating"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Job(Base):
    """
    Job model representing a document generation job.
    
    A job tracks the entire workflow from file upload to document generation.
    """
    
    __tablename__ = "jobs"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    status = Column(SQLEnum(JobStatus), default=JobStatus.PENDING, nullable=False)
    
    # Progress tracking
    current_step = Column(String(50), default="upload")
    progress_percent = Column(Integer, default=0)
    
    # Error handling
    error_message = Column(Text, nullable=True)
    error_code = Column(String(50), nullable=True)
    
    # Metadata
    total_rows = Column(Integer, default=0)
    processed_rows = Column(Integer, default=0)
    successful_docs = Column(Integer, default=0)
    failed_docs = Column(Integer, default=0)
    
    # Relationships
    template = relationship("Template", back_populates="job", uselist=False, cascade="all, delete-orphan")
    excel_file = relationship("ExcelFile", back_populates="job", uselist=False, cascade="all, delete-orphan")
    mapping = relationship("Mapping", back_populates="job", uselist=False, cascade="all, delete-orphan")
    validation_results = relationship("ValidationResult", back_populates="job", cascade="all, delete-orphan")
    generated_documents = relationship("GeneratedDocument", back_populates="job", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Job(id={self.id}, status={self.status})>"
