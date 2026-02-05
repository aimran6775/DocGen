"""
Download API Endpoints

Handle file download operations.
"""
import os
import zipfile
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import structlog

from app.db.session import get_db
from app.models import Job, JobStatus, GeneratedDocument, DocumentStatus
from app.core.config import settings

router = APIRouter()
logger = structlog.get_logger()


@router.get("/{job_id}")
async def download_all(
    job_id: str,
    db: AsyncSession = Depends(get_db),
) -> FileResponse:
    """
    Download all generated documents as a ZIP file.
    """
    # Load job with generated documents
    result = await db.execute(
        select(Job)
        .options(selectinload(Job.generated_documents))
        .where(Job.id == job_id)
    )
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job not found: {job_id}",
        )
    
    if job.status != JobStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Job not completed. Current status: {job.status}",
        )
    
    # Get completed documents
    completed_docs = [
        doc for doc in job.generated_documents
        if doc.status == DocumentStatus.COMPLETED and doc.file_path
    ]
    
    if not completed_docs:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No generated documents found",
        )
    
    # Create ZIP file
    zip_dir = Path(settings.GENERATED_DIR) / str(job_id)
    zip_dir.mkdir(parents=True, exist_ok=True)
    zip_path = zip_dir / f"documents_{job_id}.zip"
    
    # Only create ZIP if it doesn't exist or is outdated
    if not zip_path.exists():
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for doc in completed_docs:
                if os.path.exists(doc.file_path):
                    zf.write(doc.file_path, doc.filename)
    
    logger.info(
        "Download requested",
        job_id=str(job_id),
        document_count=len(completed_docs),
    )
    
    return FileResponse(
        path=str(zip_path),
        filename=f"docuflow_documents_{job_id}.zip",
        media_type="application/zip",
    )


@router.get("/{job_id}/{document_id}")
async def download_single(
    job_id: str,
    document_id: str,
    db: AsyncSession = Depends(get_db),
) -> FileResponse:
    """
    Download a single generated document.
    """
    result = await db.execute(
        select(GeneratedDocument)
        .where(GeneratedDocument.id == document_id)
        .where(GeneratedDocument.job_id == job_id)
    )
    doc = result.scalar_one_or_none()
    
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document not found: {document_id}",
        )
    
    if doc.status != DocumentStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Document not ready. Status: {doc.status}",
        )
    
    if not doc.file_path or not os.path.exists(doc.file_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document file not found",
        )
    
    return FileResponse(
        path=doc.file_path,
        filename=doc.filename,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


@router.get("/{job_id}/list")
async def list_documents(
    job_id: str,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    List all generated documents for a job.
    """
    result = await db.execute(
        select(GeneratedDocument)
        .where(GeneratedDocument.job_id == job_id)
        .order_by(GeneratedDocument.row_index)
    )
    documents = result.scalars().all()
    
    return {
        "job_id": str(job_id),
        "total": len(documents),
        "documents": [
            {
                "id": str(doc.id),
                "row_index": doc.row_index,
                "filename": doc.filename,
                "status": doc.status,
                "file_size": doc.file_size,
                "error_message": doc.error_message,
            }
            for doc in documents
        ],
    }
