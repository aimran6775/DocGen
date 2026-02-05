"""
Document Generator Service

Handles generating Word documents from templates and Excel data.
"""
import os
import re
import time
import uuid
from pathlib import Path
from typing import Any, Dict, List
from copy import deepcopy
from docx import Document
import pandas as pd
import structlog

from app.core.config import settings

logger = structlog.get_logger()


class DocumentGeneratorService:
    """Service for generating Word documents from templates and data."""
    
    # Pattern matches placeholders with spaces like {{First Name}}
    PLACEHOLDER_PATTERN = re.compile(r'\{\{([a-zA-Z_][a-zA-Z0-9_ ]*)\}\}')
    
    def replace_in_paragraph(self, paragraph, data: Dict[str, Any], mapping: Dict[str, Any]) -> None:
        """Replace placeholders in a paragraph while preserving formatting."""
        full_text = paragraph.text
        
        # Find all placeholders
        matches = self.PLACEHOLDER_PATTERN.findall(full_text)
        
        for placeholder_name in matches:
            # Strip whitespace for lookup
            placeholder_key = placeholder_name.strip()
            
            # Get the mapped column
            match_info = mapping.get(placeholder_key, {})
            column = match_info.get("column")
            
            # Get the value from data
            if column and column in data:
                value = data[column]
                # Convert to string, handle None
                value_str = "" if pd.isna(value) else str(value)
            else:
                value_str = ""
            
            # Replace in the paragraph text (use original placeholder_name with spaces)
            placeholder = f"{{{{{placeholder_name}}}}}"
            full_text = full_text.replace(placeholder, value_str)
        
        # Clear and set new text
        # We need to preserve formatting by working with runs
        if matches:
            # Simple approach: update the first run and clear others
            if paragraph.runs:
                # Collect all text with formatting preserved
                paragraph.runs[0].text = full_text
                for run in paragraph.runs[1:]:
                    run.text = ""
    
    def replace_in_table(self, table, data: Dict[str, Any], mapping: Dict[str, Any]) -> None:
        """Replace placeholders in a table."""
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    self.replace_in_paragraph(paragraph, data, mapping)
    
    def generate_document(
        self,
        template_path: str,
        data: Dict[str, Any],
        mapping: Dict[str, Any],
        output_path: str,
    ) -> Dict[str, Any]:
        """
        Generate a single document from template and data.
        
        Returns: {"success": bool, "file_path": str, "error": str}
        """
        start_time = time.time()
        
        try:
            # Open template
            doc = Document(template_path)
            
            # Replace in paragraphs
            for paragraph in doc.paragraphs:
                self.replace_in_paragraph(paragraph, data, mapping)
            
            # Replace in tables
            for table in doc.tables:
                self.replace_in_table(table, data, mapping)
            
            # Replace in headers
            for section in doc.sections:
                if section.header:
                    for paragraph in section.header.paragraphs:
                        self.replace_in_paragraph(paragraph, data, mapping)
                
                # Replace in footers
                if section.footer:
                    for paragraph in section.footer.paragraphs:
                        self.replace_in_paragraph(paragraph, data, mapping)
            
            # Save document
            doc.save(output_path)
            
            generation_time = int((time.time() - start_time) * 1000)
            file_size = os.path.getsize(output_path)
            
            return {
                "success": True,
                "file_path": output_path,
                "file_size": file_size,
                "generation_time_ms": generation_time,
            }
            
        except Exception as e:
            logger.error("Document generation failed", error=str(e))
            return {
                "success": False,
                "file_path": None,
                "error": str(e),
            }
    
    async def generate_preview(
        self,
        job_id: str,
        template_path: str,
        excel_path: str,
        mapping: Dict[str, Any],
        count: int = 3,
    ) -> List[Dict[str, Any]]:
        """
        Generate preview documents.
        
        Returns list of preview document info.
        """
        # Create output directory
        output_dir = Path(settings.GENERATED_DIR) / job_id / "preview"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Read Excel data
        df = pd.read_excel(excel_path, sheet_name=0)
        preview_count = min(count, len(df))
        
        results = []
        
        for i in range(preview_count):
            row_data = df.iloc[i].to_dict()
            
            # Generate filename
            filename = f"preview_{i + 1}.docx"
            output_path = str(output_dir / filename)
            
            # Generate document
            if template_path:
                result = self.generate_document(
                    template_path=template_path,
                    data=row_data,
                    mapping=mapping,
                    output_path=output_path,
                )
            else:
                # Zero-template mode - create simple document
                result = await self._generate_simple_document(
                    data=row_data,
                    mapping=mapping,
                    output_path=output_path,
                )
            
            if result["success"]:
                results.append({
                    "row_index": i,
                    "filename": filename,
                    "file_path": result["file_path"],
                    "file_size": result.get("file_size", 0),
                })
            else:
                results.append({
                    "row_index": i,
                    "filename": filename,
                    "error": result.get("error", "Generation failed"),
                })
        
        return results
    
    async def _generate_simple_document(
        self,
        data: Dict[str, Any],
        mapping: Dict[str, Any],
        output_path: str,
    ) -> Dict[str, Any]:
        """Generate a simple document without a template."""
        try:
            doc = Document()
            
            # Add title
            doc.add_heading("Generated Document", 0)
            
            # Add data as paragraphs
            for placeholder, match_info in mapping.items():
                column = match_info.get("column")
                if column and column in data:
                    value = data[column]
                    if not pd.isna(value):
                        doc.add_paragraph(f"{placeholder}: {value}")
            
            doc.save(output_path)
            
            return {
                "success": True,
                "file_path": output_path,
                "file_size": os.path.getsize(output_path),
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }
