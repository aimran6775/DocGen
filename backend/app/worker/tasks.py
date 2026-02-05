"""
Celery Tasks

Async tasks for document generation and maintenance.
"""
import os
import uuid
import time
from pathlib import Path
from typing import List
from celery import shared_task
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import pandas as pd
import structlog

from app.core.config import settings
from app.models import Job, JobStatus, GeneratedDocument, DocumentStatus
from app.services.document_generator import DocumentGeneratorService

logger = structlog.get_logger()

# Create sync database session for Celery tasks
engine = create_engine(settings.DATABASE_URL_SYNC)
SessionLocal = sessionmaker(bind=engine)


@shared_task(bind=True, max_retries=3)
def generate_documents_task(self, job_id: str):
    """
    Generate all documents for a job.
    
    This task runs asynchronously and updates job progress.
    """
    logger.info("Starting document generation", job_id=job_id, task_id=self.request.id)
    
    db = SessionLocal()
    generator = DocumentGeneratorService()
    
    try:
        # Load job with related data
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            logger.error("Job not found", job_id=job_id)
            return {"error": "Job not found"}
        
        # Get template and excel file
        template = job.template
        excel_file = job.excel_file
        mapping = job.mapping
        
        if not excel_file:
            raise ValueError("Excel file not found")
        
        if not mapping:
            raise ValueError("Mapping not found")
        
        # Read Excel data
        df = pd.read_excel(excel_file.file_path, sheet_name=0)
        total_rows = len(df)
        
        # Create output directory
        output_dir = Path(settings.GENERATED_DIR) / job_id / "documents"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Process each row
        successful = 0
        failed = 0
        
        for i, row in df.iterrows():
            row_data = row.to_dict()
            row_index = int(i)
            
            # Generate filename based on row data or index
            filename = _generate_filename(row_data, row_index)
            output_path = str(output_dir / filename)
            
            # Create document record
            doc_record = GeneratedDocument(
                job_id=job_id,
                row_index=row_index,
                filename=filename,
                status=DocumentStatus.GENERATING,
            )
            db.add(doc_record)
            db.commit()
            
            # Generate document
            if template:
                result = generator.generate_document(
                    template_path=template.file_path,
                    data=row_data,
                    mapping=mapping.mapping_json or {},
                    output_path=output_path,
                )
            else:
                # Zero-template mode
                result = _generate_simple_doc(row_data, mapping.mapping_json or {}, output_path)
            
            # Update document record
            if result["success"]:
                doc_record.status = DocumentStatus.COMPLETED
                doc_record.file_path = result["file_path"]
                doc_record.file_size = result.get("file_size")
                doc_record.generation_time_ms = result.get("generation_time_ms")
                successful += 1
            else:
                doc_record.status = DocumentStatus.FAILED
                doc_record.error_message = result.get("error", "Generation failed")
                failed += 1
            
            db.commit()
            
            # Update job progress
            progress = int(((row_index + 1) / total_rows) * 100)
            job.processed_rows = row_index + 1
            job.progress_percent = progress
            job.successful_docs = successful
            job.failed_docs = failed
            db.commit()
            
            # Log progress every 10%
            if (row_index + 1) % max(1, total_rows // 10) == 0:
                logger.info(
                    "Generation progress",
                    job_id=job_id,
                    progress=progress,
                    processed=row_index + 1,
                    total=total_rows,
                )
        
        # Mark job complete
        job.status = JobStatus.COMPLETED
        job.current_step = "completed"
        job.progress_percent = 100
        db.commit()
        
        logger.info(
            "Document generation completed",
            job_id=job_id,
            successful=successful,
            failed=failed,
            total=total_rows,
        )
        
        return {
            "job_id": job_id,
            "status": "completed",
            "successful": successful,
            "failed": failed,
            "total": total_rows,
        }
        
    except Exception as e:
        logger.error("Generation failed", job_id=job_id, error=str(e))
        
        # Update job status
        job = db.query(Job).filter(Job.id == job_id).first()
        if job:
            job.status = JobStatus.FAILED
            job.error_message = str(e)
            db.commit()
        
        # Retry if applicable
        if self.request.retries < self.max_retries:
            raise self.retry(exc=e, countdown=60)
        
        return {"error": str(e)}
        
    finally:
        db.close()


def _generate_filename(row_data: dict, row_index: int) -> str:
    """Generate a meaningful filename for the document."""
    # Try to use meaningful fields
    name_fields = ["name", "full_name", "company", "company_name", "client", "customer"]
    
    for field in name_fields:
        for key, value in row_data.items():
            if field in key.lower() and value and not pd.isna(value):
                # Clean the value for filename
                clean_value = str(value)[:50].strip()
                clean_value = "".join(c if c.isalnum() or c in " -_" else "_" for c in clean_value)
                return f"{clean_value}_{row_index + 1}.docx"
    
    # Fallback to row number
    return f"document_{row_index + 1:04d}.docx"


def _generate_simple_doc(row_data: dict, mapping: dict, output_path: str) -> dict:
    """Generate a simple document without template."""
    from docx import Document
    
    try:
        doc = Document()
        doc.add_heading("Generated Document", 0)
        
        for placeholder, match_info in mapping.items():
            column = match_info.get("column")
            if column and column in row_data:
                value = row_data[column]
                if not pd.isna(value):
                    doc.add_paragraph(f"{placeholder}: {value}")
        
        doc.save(output_path)
        
        return {
            "success": True,
            "file_path": output_path,
            "file_size": os.path.getsize(output_path),
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


@shared_task
def cleanup_task():
    """
    Cleanup old files and expired jobs.
    
    Runs periodically to free up disk space.
    """
    import shutil
    from datetime import datetime, timedelta
    
    logger.info("Starting cleanup task")
    
    # Cleanup temp files older than 24 hours
    temp_dir = Path(settings.TEMP_DIR)
    if temp_dir.exists():
        cutoff = time.time() - (24 * 3600)
        for item in temp_dir.iterdir():
            if item.stat().st_mtime < cutoff:
                if item.is_dir():
                    shutil.rmtree(item)
                else:
                    item.unlink()
    
    logger.info("Cleanup task completed")
