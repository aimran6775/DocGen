"""
Generation API Endpoints

Handle document generation operations.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import structlog

from app.db.session import get_db
from app.models import Job, JobStatus, ValidationResult, ValidationPhase
from app.schemas.generate import GenerateRequest, GenerateResponse, PreviewResponse
from app.core.config import settings

router = APIRouter()
logger = structlog.get_logger()


def run_generation_sync(job_id: str, output_format: str = "pdf"):
    """Run document generation synchronously (for local dev without Celery)."""
    import os
    import uuid
    import re
    from pathlib import Path
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    import pandas as pd
    from app.models import GeneratedDocument, DocumentStatus
    from app.services.document_generator import DocumentGeneratorService
    
    # Create sync database session
    engine = create_engine(settings.DATABASE_URL_SYNC)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    generator = DocumentGeneratorService()
    
    try:
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            return {"error": "Job not found"}
        
        template = job.template
        excel_file = job.excel_file
        mapping = job.mapping
        
        if not excel_file:
            raise ValueError("Excel file not found")
        if not mapping:
            raise ValueError("Mapping not found")
        
        df = pd.read_excel(excel_file.file_path, sheet_name=0)
        total_rows = len(df)
        
        output_dir = Path(settings.GENERATED_DIR) / job_id / "documents"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        successful = 0
        failed = 0
        
        # Get the first column name for filename generation
        first_column = df.columns[0] if len(df.columns) > 0 else None
        
        for i, row in df.iterrows():
            row_data = row.to_dict()
            row_index = int(i)
            
            # Generate filename using first column value
            if first_column and first_column in row_data:
                name_val = str(row_data[first_column])
            else:
                name_val = f"document_{row_index + 1}"
            
            # Clean filename - remove special characters
            safe_name = re.sub(r'[^\w\s-]', '', name_val).strip()
            safe_name = re.sub(r'[\s]+', '_', safe_name)
            
            # Always generate DOCX first, then convert to PDF if needed
            docx_filename = f"{safe_name}_{row_index + 1}.docx"
            docx_path = str(output_dir / docx_filename)
            
            # Set final filename based on format
            if output_format == "pdf":
                final_filename = f"{safe_name}_{row_index + 1}.pdf"
            else:
                final_filename = docx_filename
            
            output_path = docx_path  # Always generate DOCX first
            
            doc_record = GeneratedDocument(
                job_id=job_id,
                row_index=row_index,
                filename=final_filename,
                status=DocumentStatus.GENERATING,
            )
            db.add(doc_record)
            db.commit()
            
            if template:
                result = generator.generate_document(
                    template_path=template.file_path,
                    data=row_data,
                    mapping=mapping.mapping_json or {},
                    output_path=output_path,
                )
            else:
                result = {"success": False, "error": "No template"}
            
            if result["success"]:
                final_path = docx_path
                
                # Convert to PDF if requested
                if output_format == "pdf":
                    try:
                        from docx2pdf import convert
                        pdf_path = str(output_dir / final_filename)
                        convert(docx_path, pdf_path)
                        # Remove the intermediate DOCX file
                        if os.path.exists(pdf_path):
                            os.remove(docx_path)
                            final_path = pdf_path
                            result["file_size"] = os.path.getsize(pdf_path)
                    except Exception as pdf_err:
                        logger.warning(f"PDF conversion failed, keeping DOCX: {pdf_err}")
                        # Keep the DOCX file
                        doc_record.filename = docx_filename
                        final_path = docx_path
                
                doc_record.status = DocumentStatus.COMPLETED
                doc_record.file_path = final_path
                doc_record.file_size = result.get("file_size")
                doc_record.generation_time_ms = result.get("generation_time_ms")
                successful += 1
            else:
                doc_record.status = DocumentStatus.FAILED
                doc_record.error_message = result.get("error", "Generation failed")
                failed += 1
            
            db.commit()
            
            progress = int(((row_index + 1) / total_rows) * 100)
            job.processed_rows = row_index + 1
            job.progress_percent = progress
            job.successful_docs = successful
            job.failed_docs = failed
            db.commit()
        
        job.status = JobStatus.COMPLETED
        job.current_step = "completed"
        job.progress_percent = 100
        db.commit()
        
        logger.info("Generation completed", job_id=job_id, successful=successful, failed=failed)
        return {"job_id": job_id, "status": "completed", "successful": successful, "failed": failed}
        
    except Exception as e:
        logger.error("Generation failed", job_id=job_id, error=str(e))
        job = db.query(Job).filter(Job.id == job_id).first()
        if job:
            job.status = JobStatus.FAILED
            job.error_message = str(e)
            db.commit()
        return {"error": str(e)}
    finally:
        db.close()


@router.post("/preview/{job_id}", response_model=PreviewResponse)
async def generate_preview(
    job_id: str,
    count: int = 3,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Generate preview documents (1-3 samples).
    
    Preview mode generates a small number of documents for user review
    before committing to full bulk generation.
    """
    if count < 1 or count > 5:
        count = 3
    
    # Load job with validation results
    result = await db.execute(
        select(Job)
        .options(
            selectinload(Job.template),
            selectinload(Job.excel_file),
            selectinload(Job.mapping),
            selectinload(Job.validation_results),
        )
        .where(Job.id == job_id)
    )
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job not found: {job_id}",
        )
    
    # Check prerequisites
    if not job.excel_file:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Excel file not uploaded",
        )
    
    if not job.mapping:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mapping not generated",
        )
    
    # Check validation passed (at least structural)
    structural_valid = any(
        v.phase == ValidationPhase.STRUCTURAL and v.is_valid
        for v in job.validation_results
    )
    
    if not structural_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Validation must pass before generating documents",
        )
    
    # Import here to avoid circular imports
    from app.services.document_generator import DocumentGeneratorService
    
    # Generate preview documents
    generator = DocumentGeneratorService()
    preview_count = min(count, job.excel_file.row_count)
    
    preview_docs = await generator.generate_preview(
        job_id=str(job_id),
        template_path=job.template.file_path if job.template else None,
        excel_path=job.excel_file.file_path,
        mapping=job.mapping.mapping_json,
        count=preview_count,
    )
    
    logger.info(
        "Preview generated",
        job_id=str(job_id),
        count=len(preview_docs),
    )
    
    return {
        "job_id": str(job_id),
        "preview_count": len(preview_docs),
        "documents": preview_docs,
    }


@router.post("/{job_id}", response_model=GenerateResponse)
async def start_generation(
    job_id: str,
    request: GenerateRequest = None,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Start bulk document generation.
    
    This triggers async processing via Celery workers.
    Returns immediately with a task ID for status polling.
    """
    # Load job with validation results
    result = await db.execute(
        select(Job)
        .options(
            selectinload(Job.template),
            selectinload(Job.excel_file),
            selectinload(Job.mapping),
            selectinload(Job.validation_results),
        )
        .where(Job.id == job_id)
    )
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job not found: {job_id}",
        )
    
    # Check prerequisites
    if not job.excel_file:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Excel file not uploaded",
        )
    
    if not job.mapping:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mapping not generated",
        )
    
    # Check not already generating
    if job.status == JobStatus.GENERATING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Generation already in progress",
        )
    
    # Check validation passed
    structural_valid = any(
        v.phase == ValidationPhase.STRUCTURAL and v.is_valid
        for v in job.validation_results
    )
    
    if not structural_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Validation must pass before generating documents",
        )
    
    # Update job status
    job.status = JobStatus.GENERATING
    job.current_step = "generating"
    job.progress_percent = 0
    job.processed_rows = 0
    
    await db.commit()
    
    # Get output format from request
    output_format = request.output_format if request else "pdf"
    
    # Run sync for local dev (no Celery), or use Celery in production
    if settings.USE_SQLITE:
        # Run synchronously for local dev
        import threading
        thread = threading.Thread(target=run_generation_sync, args=(str(job_id), output_format))
        thread.start()
        task_id = f"sync-{job_id}"
    else:
        # Use Celery for production
        from app.worker.tasks import generate_documents_task
        task = generate_documents_task.delay(str(job_id), output_format)
        task_id = task.id
    
    logger.info(
        "Generation started",
        job_id=str(job_id),
        task_id=task_id,
        total_rows=job.total_rows,
        output_format=output_format,
    )
    
    return {
        "job_id": str(job_id),
        "task_id": task_id,
        "status": "generating",
        "total_documents": job.total_rows,
        "message": f"Document generation started (format: {output_format}). Poll job status for progress.",
    }


@router.get("/{job_id}/progress")
async def get_generation_progress(
    job_id: str,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Get document generation progress.
    """
    result = await db.execute(
        select(Job).where(Job.id == job_id)
    )
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job not found: {job_id}",
        )
    
    return {
        "job_id": str(job_id),
        "status": job.status,
        "progress_percent": job.progress_percent,
        "processed_rows": job.processed_rows,
        "total_rows": job.total_rows,
        "successful_docs": job.successful_docs,
        "failed_docs": job.failed_docs,
        "error_message": job.error_message,
    }
