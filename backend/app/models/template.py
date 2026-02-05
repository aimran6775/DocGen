"""
Template Model

Represents an uploaded Word document template.
"""
import uuid
from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import Base, JSONB


class Template(Base):
    """
    Template model representing an uploaded Word document template.
    
    Stores template metadata and extracted placeholder information.
    """
    
    __tablename__ = "templates"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    job_id = Column(String(36), ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    
    # File information
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=False)
    mime_type = Column(String(100), nullable=True)
    
    # Extracted placeholders
    # Format: [{"name": "field_name", "location": "paragraph|table|header", "count": 1}]
    placeholders = Column(JSONB, default=list)
    placeholder_count = Column(Integer, default=0)
    
    # Relationship
    job = relationship("Job", back_populates="template")
    
    def __repr__(self) -> str:
        return f"<Template(id={self.id}, filename={self.filename})>"
