"""
Upload API Endpoints

Handle file uploads for templates and Excel files.
"""
import os
import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import structlog
import aiofiles

from app.db.session import get_db
from app.models import Job, JobStatus, Template, ExcelFile
from app.core.config import settings
from app.core.exceptions import FileTooLargeError, UnsupportedFileTypeError
from app.schemas.upload import UploadResponse, TemplateResponse, ExcelResponse
from app.services.excel_parser import ExcelParserService
from app.services.template_parser import TemplateParserService

router = APIRouter()
logger = structlog.get_logger()


def validate_file(file: UploadFile, allowed_types: list[str]) -> None:
    """Validate uploaded file."""
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required",
        )
    
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in allowed_types:
        raise UnsupportedFileTypeError(ext, allowed_types)


async def save_upload(file: UploadFile, job_id: str, subdir: str) -> tuple[str, str, int]:
    """Save uploaded file and return (stored_filename, file_path, file_size)."""
    # Create directory
    upload_dir = Path(settings.UPLOAD_DIR) / job_id / subdir
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate unique filename
    ext = file.filename.rsplit(".", 1)[-1].lower()
    stored_filename = f"{uuid.uuid4()}.{ext}"
    file_path = upload_dir / stored_filename
    
    # Save file
    file_size = 0
    async with aiofiles.open(file_path, "wb") as f:
        while chunk := await file.read(1024 * 1024):  # 1MB chunks
            file_size += len(chunk)
            if file_size > settings.MAX_UPLOAD_SIZE:
                # Clean up and raise error
                os.unlink(file_path)
                raise FileTooLargeError(file_size, settings.MAX_UPLOAD_SIZE)
            await f.write(chunk)
    
    return stored_filename, str(file_path), file_size


@router.post("/template/{job_id}", response_model=TemplateResponse)
async def upload_template(
    job_id: str,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
) -> Template:
    """
    Upload a Word template file (.docx).
    
    The template should contain placeholders in the format {{field_name}}.
    """
    # Validate job exists
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job not found: {job_id}",
        )
    
    # Validate file
    validate_file(file, ["docx"])
    
    # Save file
    stored_filename, file_path, file_size = await save_upload(file, job_id, "templates")
    
    # Parse template to extract placeholders
    parser = TemplateParserService()
    placeholders = await parser.extract_placeholders(file_path)
    
    # Delete existing template if any
    existing = await db.execute(select(Template).where(Template.job_id == job_id))
    if existing_template := existing.scalar_one_or_none():
        await db.delete(existing_template)
    
    # Create template record
    template = Template(
        job_id=job_id,
        filename=stored_filename,
        original_filename=file.filename,
        file_path=file_path,
        file_size=file_size,
        mime_type=file.content_type,
        placeholders=placeholders,
        placeholder_count=len(placeholders),
    )
    db.add(template)
    
    # Update job status
    job.status = JobStatus.UPLOADING
    job.current_step = "template_uploaded"
    
    await db.commit()
    await db.refresh(template)
    
    logger.info(
        "Template uploaded",
        job_id=job_id,
        filename=file.filename,
        placeholders=len(placeholders),
    )
    
    return template


@router.post("/excel/{job_id}", response_model=ExcelResponse)
async def upload_excel(
    job_id: str,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
) -> ExcelFile:
    """
    Upload an Excel file (.xlsx, .xls).
    
    Each row in the Excel file will generate one document.
    Maximum 1,000 rows supported.
    """
    # Validate job exists
    result = await db.execute(select(Job).where(Job.id == job_id))
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job not found: {job_id}",
        )
    
    # Validate file
    validate_file(file, ["xlsx", "xls"])
    
    # Save file
    stored_filename, file_path, file_size = await save_upload(file, job_id, "excel")
    
    # Parse Excel to extract schema
    parser = ExcelParserService()
    schema = await parser.parse_schema(file_path)
    
    # Validate row count
    if schema["row_count"] > settings.MAX_ROWS_PER_EXCEL:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Excel file has {schema['row_count']} rows, maximum allowed is {settings.MAX_ROWS_PER_EXCEL}",
        )
    
    # Delete existing excel file if any
    existing = await db.execute(select(ExcelFile).where(ExcelFile.job_id == job_id))
    if existing_excel := existing.scalar_one_or_none():
        await db.delete(existing_excel)
    
    # Create excel file record
    excel_file = ExcelFile(
        job_id=job_id,
        filename=stored_filename,
        original_filename=file.filename,
        file_path=file_path,
        file_size=file_size,
        mime_type=file.content_type,
        sheet_name=schema["sheet_name"],
        sheet_count=schema["sheet_count"],
        columns=schema["columns"],
        column_count=len(schema["columns"]),
        row_count=schema["row_count"],
        null_counts=schema["null_counts"],
    )
    db.add(excel_file)
    
    # Update job
    job.status = JobStatus.PARSING
    job.current_step = "excel_uploaded"
    job.total_rows = schema["row_count"]
    
    await db.commit()
    await db.refresh(excel_file)
    
    logger.info(
        "Excel uploaded",
        job_id=job_id,
        filename=file.filename,
        rows=schema["row_count"],
        columns=len(schema["columns"]),
    )
    
    return excel_file
