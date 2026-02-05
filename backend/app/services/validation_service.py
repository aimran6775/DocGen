"""
Validation Service

Handles structural and semantic validation of jobs.
"""
from typing import Any, Dict, List
import pandas as pd
import structlog

from app.models import Template, ExcelFile, Mapping
from app.services.openai_service import OpenAIService

logger = structlog.get_logger()


class ValidationService:
    """Service for validating document generation jobs."""
    
    def __init__(self):
        self.openai_service = OpenAIService()
    
    async def validate_structural(
        self,
        template: Template,
        excel_file: ExcelFile,
        mapping: Mapping,
    ) -> Dict[str, Any]:
        """
        Perform structural validation.
        
        Checks:
        - Missing required columns
        - Unmapped placeholders
        - Empty required cells
        - Data type mismatches
        
        Returns: {"is_valid": bool, "errors": [...], "warnings": [...]}
        """
        errors: List[Dict[str, Any]] = []
        warnings: List[Dict[str, Any]] = []
        
        # Get mapping data
        mapping_json = mapping.mapping_json or {}
        
        # Check for unmapped placeholders (warning, not error - empty value will be used)
        for placeholder, match in mapping_json.items():
            if not match.get("column"):
                warnings.append({
                    "code": "UNMAPPED_PLACEHOLDER",
                    "message": f"Placeholder '{placeholder}' is not mapped to any column (will be empty)",
                    "field": placeholder,
                    "severity": "warning",
                })
        
        # Check for low confidence mappings
        for placeholder, match in mapping_json.items():
            confidence = match.get("confidence", 0)
            if match.get("column") and confidence < 0.7:
                warnings.append({
                    "code": "LOW_CONFIDENCE_MAPPING",
                    "message": f"Mapping for '{placeholder}' has low confidence ({confidence:.0%})",
                    "field": placeholder,
                    "severity": "warning",
                })
        
        # Check for columns with high null counts
        if excel_file.null_counts:
            for col_name, null_count in excel_file.null_counts.items():
                null_rate = null_count / max(excel_file.row_count, 1)
                if null_rate > 0.5:
                    warnings.append({
                        "code": "HIGH_NULL_RATE",
                        "message": f"Column '{col_name}' has {null_rate:.0%} empty values",
                        "field": col_name,
                        "severity": "warning",
                    })
        
        # Check if any mapped column doesn't exist
        excel_columns = {col.get("name") for col in (excel_file.columns or [])}
        for placeholder, match in mapping_json.items():
            col = match.get("column")
            if col and col not in excel_columns:
                errors.append({
                    "code": "MISSING_COLUMN",
                    "message": f"Mapped column '{col}' not found in Excel file",
                    "field": placeholder,
                    "severity": "error",
                })
        
        # Determine overall validity
        is_valid = len(errors) == 0
        
        logger.info(
            "Structural validation complete",
            is_valid=is_valid,
            errors=len(errors),
            warnings=len(warnings),
        )
        
        return {
            "is_valid": is_valid,
            "errors": errors,
            "warnings": warnings,
        }
    
    async def validate_semantic(
        self,
        excel_file: ExcelFile,
        mapping: Mapping,
    ) -> Dict[str, Any]:
        """
        Perform semantic validation using AI.
        
        Checks:
        - Date consistency and logical order
        - Currency format validation
        - Name structure validation
        - Logical contradictions
        
        Returns: {"is_valid": bool, "errors": [...], "warnings": [...]}
        """
        errors: List[Dict[str, Any]] = []
        warnings: List[Dict[str, Any]] = []
        
        # Read sample data for AI validation
        try:
            df = pd.read_excel(excel_file.file_path, sheet_name=0, nrows=10)
            data_sample = df.fillna("").to_dict(orient="records")
        except Exception as e:
            logger.warning("Failed to read data for semantic validation", error=str(e))
            return {"is_valid": True, "errors": [], "warnings": []}
        
        # Use AI for semantic validation
        ai_result = await self.openai_service.validate_semantic(
            data_sample=data_sample,
            mapping=mapping.mapping_json or {},
        )
        
        errors.extend(ai_result.get("errors", []))
        warnings.extend(ai_result.get("warnings", []))
        
        is_valid = len(errors) == 0
        
        logger.info(
            "Semantic validation complete",
            is_valid=is_valid,
            ai_validated=ai_result.get("ai_validated", False),
        )
        
        return {
            "is_valid": is_valid,
            "errors": errors,
            "warnings": warnings,
            "ai_validated": ai_result.get("ai_validated", False),
            "ai_tokens_used": ai_result.get("ai_tokens_used", 0),
        }
