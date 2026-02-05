"""
Generated Document Model

Represents a generated Word document from a single Excel row.
"""
import uuid
from enum import Enum
from sqlalchemy import Column, String, Integer, Text, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from app.models.base import Base


class DocumentStatus(str, Enum):
    """Document generation status enumeration."""
    PENDING = "pending"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"


class GeneratedDocument(Base):
    """
    GeneratedDocument model representing a generated output document.
    
    Each row in Excel produces one generated document.
    """
    
    __tablename__ = "generated_documents"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    job_id = Column(String(36), ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    
    # Row tracking
    row_index = Column(Integer, nullable=False)  # 0-based row index in Excel
    
    # File information
    filename = Column(String(255), nullable=True)
    file_path = Column(String(500), nullable=True)
    file_size = Column(Integer, nullable=True)
    
    # Status
    status = Column(SQLEnum(DocumentStatus), default=DocumentStatus.PENDING, nullable=False)
    
    # Error handling
    error_message = Column(Text, nullable=True)
    
    # Generation metadata
    generation_time_ms = Column(Integer, nullable=True)  # Time to generate in milliseconds
    
    # Relationship
    job = relationship("Job", back_populates="generated_documents")
    
    def __repr__(self) -> str:
        return f"<GeneratedDocument(id={self.id}, row={self.row_index}, status={self.status})>"
