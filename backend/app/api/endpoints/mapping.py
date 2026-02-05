"""
Mapping API Endpoints

Handle column-to-placeholder mapping operations.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import structlog

from app.db.session import get_db
from app.models import Job, JobStatus, Template, ExcelFile, Mapping
from app.schemas.mapping import MappingResponse, MappingUpdate, AutoMappingRequest
from app.services.mapping_engine import MappingEngineService

router = APIRouter()
logger = structlog.get_logger()


@router.post("/auto/{job_id}", response_model=MappingResponse)
async def generate_auto_mapping(
    job_id: str,
    request: AutoMappingRequest = None,
    db: AsyncSession = Depends(get_db),
) -> Mapping:
    """
    Generate automatic mapping between Excel columns and template placeholders.
    
    Uses heuristic matching first, then AI-assisted matching for unresolved fields.
    """
    # Load job with template and excel file
    result = await db.execute(
        select(Job)
        .options(selectinload(Job.template), selectinload(Job.excel_file))
        .where(Job.id == job_id)
    )
    job = result.scalar_one_or_none()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job not found: {job_id}",
        )
    
    if not job.excel_file:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Excel file not uploaded",
        )
    
    # Template is optional (zero-template mode)
    placeholders = job.template.placeholders if job.template else []
    columns = job.excel_file.columns
    
    # Generate mapping
    use_ai = request.use_ai if request else True
    mapping_service = MappingEngineService()
    mapping_result = await mapping_service.generate_mapping(
        placeholders=placeholders,
        columns=columns,
        use_ai=use_ai,
    )
    
    # Delete existing mapping if any
    existing = await db.execute(select(Mapping).where(Mapping.job_id == job_id))
    if existing_mapping := existing.scalar_one_or_none():
        await db.delete(existing_mapping)
    
    # Create mapping record
    mapping = Mapping(
        job_id=job_id,
        mapping_json=mapping_result["mapping"],
        confidence_scores=mapping_result["confidence_scores"],
        average_confidence=mapping_result["average_confidence"],
        total_placeholders=len(placeholders),
        mapped_count=mapping_result["mapped_count"],
        unmapped_count=mapping_result["unmapped_count"],
        ai_assisted=mapping_result["ai_assisted"],
        ai_tokens_used=mapping_result.get("ai_tokens_used", 0),
    )
    db.add(mapping)
    
    # Update job status
    job.status = JobStatus.MAPPING
    job.current_step = "mapping_generated"
    
    await db.commit()
    await db.refresh(mapping)
    
    logger.info(
        "Mapping generated",
        job_id=str(job_id),
        mapped=mapping.mapped_count,
        unmapped=mapping.unmapped_count,
        ai_assisted=mapping.ai_assisted,
    )
    
    return mapping


@router.post("/{job_id}/generate", response_model=MappingResponse)
async def generate_mapping_alias(
    job_id: str,
    request: AutoMappingRequest = None,
    db: AsyncSession = Depends(get_db),
) -> Mapping:
    """Alias for /auto/{job_id} - Generate automatic mapping."""
    return await generate_auto_mapping(job_id, request, db)


@router.post("/{job_id}/confirm", response_model=MappingResponse)
async def confirm_mapping(
    job_id: str,
    update: MappingUpdate = None,
    db: AsyncSession = Depends(get_db),
) -> Mapping:
    """Confirm the current mapping, optionally with updates."""
    result = await db.execute(select(Mapping).where(Mapping.job_id == job_id))
    mapping = result.scalar_one_or_none()
    
    if not mapping:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mapping not found for job: {job_id}. Generate mapping first.",
        )
    
    # Apply updates if provided
    if update and update.mapping_json:
        mapping.mapping_json = update.mapping_json
        mapping.is_manual_override = True
        mapping.override_count = len(update.mapping_json)
        mapping.mapped_count = sum(
            1 for v in update.mapping_json.values()
            if v.get("column") is not None
        )
        mapping.unmapped_count = mapping.total_placeholders - mapping.mapped_count
    
    # Mark as confirmed by updating the job
    job_result = await db.execute(select(Job).where(Job.id == job_id))
    job = job_result.scalar_one_or_none()
    if job:
        job.current_step = "mapping_confirmed"
    
    await db.commit()
    await db.refresh(mapping)
    
    logger.info("Mapping confirmed", job_id=str(job_id))
    return mapping


@router.get("/{job_id}", response_model=MappingResponse)
async def get_mapping(
    job_id: str,
    db: AsyncSession = Depends(get_db),
) -> Mapping:
    """
    Get the current mapping for a job.
    """
    result = await db.execute(select(Mapping).where(Mapping.job_id == job_id))
    mapping = result.scalar_one_or_none()
    
    if not mapping:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mapping not found for job: {job_id}",
        )
    
    return mapping


@router.put("/{job_id}", response_model=MappingResponse)
async def update_mapping(
    job_id: str,
    update: MappingUpdate,
    db: AsyncSession = Depends(get_db),
) -> Mapping:
    """
    Update mapping with manual overrides.
    
    Allows users to correct or modify auto-generated mappings.
    """
    result = await db.execute(select(Mapping).where(Mapping.job_id == job_id))
    mapping = result.scalar_one_or_none()
    
    if not mapping:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mapping not found for job: {job_id}",
        )
    
    # Apply updates
    if update.mapping_json:
        mapping.mapping_json = update.mapping_json
        mapping.is_manual_override = True
        mapping.override_count = len(update.mapping_json)
        
        # Recalculate counts
        mapping.mapped_count = sum(
            1 for v in update.mapping_json.values()
            if v.get("column") is not None
        )
        mapping.unmapped_count = mapping.total_placeholders - mapping.mapped_count
    
    await db.commit()
    await db.refresh(mapping)
    
    logger.info(
        "Mapping updated",
        job_id=str(job_id),
        overrides=mapping.override_count,
    )
    
    return mapping
