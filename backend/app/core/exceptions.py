"""
Custom Exception Classes

Centralized exception handling for the application.
"""
from typing import Any, Dict, Optional


class DocuFlowException(Exception):
    """Base exception for DocuFlow application."""
    
    def __init__(
        self,
        message: str,
        error_code: str = "INTERNAL_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)


class ValidationError(DocuFlowException):
    """Raised when validation fails."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, "VALIDATION_ERROR", details)


class FileProcessingError(DocuFlowException):
    """Raised when file processing fails."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, "FILE_PROCESSING_ERROR", details)


class TemplateError(DocuFlowException):
    """Raised when template processing fails."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, "TEMPLATE_ERROR", details)


class ExcelError(DocuFlowException):
    """Raised when Excel processing fails."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, "EXCEL_ERROR", details)


class MappingError(DocuFlowException):
    """Raised when mapping fails."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, "MAPPING_ERROR", details)


class GenerationError(DocuFlowException):
    """Raised when document generation fails."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, "GENERATION_ERROR", details)


class StorageError(DocuFlowException):
    """Raised when storage operations fail."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, "STORAGE_ERROR", details)


class AIServiceError(DocuFlowException):
    """Raised when AI service calls fail."""
    
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message, "AI_SERVICE_ERROR", details)


class JobNotFoundError(DocuFlowException):
    """Raised when a job is not found."""
    
    def __init__(self, job_id: str):
        super().__init__(
            f"Job not found: {job_id}",
            "JOB_NOT_FOUND",
            {"job_id": job_id},
        )


class FileTooLargeError(DocuFlowException):
    """Raised when uploaded file exceeds size limit."""
    
    def __init__(self, size: int, max_size: int):
        super().__init__(
            f"File size ({size} bytes) exceeds maximum allowed ({max_size} bytes)",
            "FILE_TOO_LARGE",
            {"size": size, "max_size": max_size},
        )


class UnsupportedFileTypeError(DocuFlowException):
    """Raised when file type is not supported."""
    
    def __init__(self, file_type: str, allowed_types: list):
        super().__init__(
            f"File type '{file_type}' is not supported. Allowed: {', '.join(allowed_types)}",
            "UNSUPPORTED_FILE_TYPE",
            {"file_type": file_type, "allowed_types": allowed_types},
        )
