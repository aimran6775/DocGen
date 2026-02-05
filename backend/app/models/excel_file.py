"""
Excel File Model

Represents an uploaded Excel file with parsed schema information.
"""
import uuid
from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import Base, JSONB


class ExcelFile(Base):
    """
    ExcelFile model representing an uploaded Excel data source.
    
    Stores Excel metadata and parsed column/schema information.
    """
    
    __tablename__ = "excel_files"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    job_id = Column(String(36), ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    
    # File information
    filename = Column(String(255), nullable=False)
    original_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size = Column(Integer, nullable=False)
    mime_type = Column(String(100), nullable=True)
    
    # Sheet information
    sheet_name = Column(String(255), nullable=True)
    sheet_count = Column(Integer, default=1)
    
    # Parsed data
    # Format: [{"name": "column_name", "normalized": "column_name", "type": "string|number|date", "sample": "..."}]
    columns = Column(JSONB, default=list)
    column_count = Column(Integer, default=0)
    row_count = Column(Integer, default=0)
    
    # Data quality
    null_counts = Column(JSONB, default=dict)  # {"column_name": 5}
    
    # Relationship
    job = relationship("Job", back_populates="excel_file")
    
    def __repr__(self) -> str:
        return f"<ExcelFile(id={self.id}, filename={self.filename}, rows={self.row_count})>"
