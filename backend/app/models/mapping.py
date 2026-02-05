"""
Mapping Model

Represents the mapping between Excel columns and template placeholders.
"""
import uuid
from sqlalchemy import Column, String, Integer, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import Base, JSONB


class Mapping(Base):
    """
    Mapping model representing Excel column to template placeholder mappings.
    
    Stores both auto-generated and user-overridden mappings.
    """
    
    __tablename__ = "mappings"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    job_id = Column(String(36), ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    
    # Mapping data
    # Format: {"placeholder_name": {"column": "excel_column", "confidence": 0.95, "method": "exact|fuzzy|ai"}}
    mapping_json = Column(JSONB, default=dict)
    
    # Confidence scores
    # Format: {"placeholder_name": 0.95}
    confidence_scores = Column(JSONB, default=dict)
    average_confidence = Column(Integer, default=0)  # 0-100
    
    # Mapping statistics
    total_placeholders = Column(Integer, default=0)
    mapped_count = Column(Integer, default=0)
    unmapped_count = Column(Integer, default=0)
    
    # Override tracking
    is_manual_override = Column(Boolean, default=False)
    override_count = Column(Integer, default=0)
    
    # AI usage
    ai_assisted = Column(Boolean, default=False)
    ai_tokens_used = Column(Integer, default=0)
    
    # Relationship
    job = relationship("Job", back_populates="mapping")
    
    def __repr__(self) -> str:
        return f"<Mapping(id={self.id}, mapped={self.mapped_count}/{self.total_placeholders})>"
