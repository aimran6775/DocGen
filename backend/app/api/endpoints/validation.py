"""
Validation API Endpoints

Handle document validation operations.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import structlog

from app.db.session import get_db
from app.models import Job, JobStatus, Mapping, ValidationResult, ValidationPhase
from app.schemas.validation import ValidationResponse, ValidationRequest
from app.services.validation_service import ValidationService

router = APIRouter()
logger = structlog.get_logger()


@router.post("/{job_id}", response_model=ValidationResponse)
async def validate_job(
    job_id: str,
    request: ValidationRequest = None,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Run validation on the job.
    
    Phase 1: Structural validation (missing columns, unmapped fields, etc.)
    Phase 2: Semantic validation with AI (date formats, logical consistency, etc.)
    """
    # Load job with all related data
    result = await db.execute(
        select(Job)
        .options(
            selectinload(Job.template),
            selectinload(Job.excel_file),
            selectinload(Job.mapping),
        )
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
    
    if not job.mapping:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mapping not generated",
        )
    
    # Run validation
    validation_service = ValidationService()
    
    # Phase 1: Structural validation
    structural_result = await validation_service.validate_structural(
        template=job.template,
        excel_file=job.excel_file,
        mapping=job.mapping,
    )
    
    # Delete existing structural validation if any
    await db.execute(
        select(ValidationResult)
        .where(ValidationResult.job_id == job_id)
        .where(ValidationResult.phase == ValidationPhase.STRUCTURAL)
    )
    
    structural_validation = ValidationResult(
        job_id=job_id,
        phase=ValidationPhase.STRUCTURAL,
        is_valid=structural_result["is_valid"],
        errors=structural_result["errors"],
        warnings=structural_result["warnings"],
        info=structural_result.get("info", []),
        error_count=len(structural_result["errors"]),
        warning_count=len(structural_result["warnings"]),
        info_count=len(structural_result.get("info", [])),
    )
    db.add(structural_validation)
    
    # Phase 2: Semantic validation (if requested and structural passed)
    semantic_validation = None
    run_semantic = request.run_semantic if request else True
    
    if run_semantic and structural_result["is_valid"]:
        semantic_result = await validation_service.validate_semantic(
            excel_file=job.excel_file,
            mapping=job.mapping,
        )
        
        semantic_validation = ValidationResult(
            job_id=job_id,
            phase=ValidationPhase.SEMANTIC,
            is_valid=semantic_result["is_valid"],
            errors=semantic_result["errors"],
            warnings=semantic_result["warnings"],
            info=semantic_result.get("info", []),
            error_count=len(semantic_result["errors"]),
            warning_count=len(semantic_result["warnings"]),
            info_count=len(semantic_result.get("info", [])),
            ai_validated=semantic_result.get("ai_validated", False),
            ai_tokens_used=semantic_result.get("ai_tokens_used", 0),
        )
        db.add(semantic_validation)
    
    # Update job status
    job.status = JobStatus.VALIDATING
    job.current_step = "validation_complete"
    
    await db.commit()
    
    # Prepare response
    response = {
        "job_id": str(job_id),
        "is_valid": structural_result["is_valid"],
        "structural": {
            "is_valid": structural_result["is_valid"],
            "errors": structural_result["errors"],
            "warnings": structural_result["warnings"],
        },
    }
    
    if semantic_validation:
        await db.refresh(semantic_validation)
        response["semantic"] = {
            "is_valid": semantic_validation.is_valid,
            "errors": semantic_validation.errors,
            "warnings": semantic_validation.warnings,
        }
        response["is_valid"] = response["is_valid"] and semantic_validation.is_valid
    
    logger.info(
        "Validation complete",
        job_id=str(job_id),
        is_valid=response["is_valid"],
        errors=structural_validation.error_count,
        warnings=structural_validation.warning_count,
    )
    
    return response


@router.get("/{job_id}", response_model=ValidationResponse)
async def get_validation_results(
    job_id: str,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    Get validation results for a job.
    """
    result = await db.execute(
        select(ValidationResult).where(ValidationResult.job_id == job_id)
    )
    validations = result.scalars().all()
    
    if not validations:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Validation results not found for job: {job_id}",
        )
    
    response = {"job_id": str(job_id), "is_valid": True}
    
    for v in validations:
        phase_data = {
            "is_valid": v.is_valid,
            "errors": v.errors,
            "warnings": v.warnings,
        }
        
        if v.phase == ValidationPhase.STRUCTURAL:
            response["structural"] = phase_data
        else:
            response["semantic"] = phase_data
        
        if not v.is_valid:
            response["is_valid"] = False
    
    return response
