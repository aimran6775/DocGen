"""
Template Parser Service

Handles parsing Word templates and extracting placeholders.
"""
import re
from typing import Any, Dict, List
from docx import Document
from docx.opc.exceptions import PackageNotFoundError
import structlog

logger = structlog.get_logger()


class TemplateParserService:
    """Service for parsing Word templates and extracting placeholders."""
    
    # Regex pattern for placeholders: {{field_name}} or {{Field Name}} (with spaces)
    # Matches: letters, numbers, underscores, and spaces
    PLACEHOLDER_PATTERN = re.compile(r'\{\{([a-zA-Z_][a-zA-Z0-9_ ]*)\}\}')
    
    def extract_from_text(self, text: str) -> List[str]:
        """Extract placeholder names from text."""
        if not text:
            return []
        # Strip extra spaces from placeholder names
        return [name.strip() for name in self.PLACEHOLDER_PATTERN.findall(text)]
    
    async def extract_placeholders(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Extract all placeholders from a Word template.
        
        Searches in:
        - Paragraphs
        - Tables
        - Headers
        - Footers
        
        Returns:
            List of placeholder info dicts:
            [{"name": "field_name", "location": "paragraph", "count": 1}]
        """
        logger.info("Extracting placeholders from template", file_path=file_path)
        
        try:
            doc = Document(file_path)
        except PackageNotFoundError:
            raise ValueError("Invalid or corrupted Word document")
        except Exception as e:
            logger.error("Failed to open template", error=str(e))
            raise ValueError(f"Failed to open template: {str(e)}")
        
        # Track placeholders with their locations and counts
        placeholder_map: Dict[str, Dict[str, Any]] = {}
        
        def add_placeholder(name: str, location: str):
            if name not in placeholder_map:
                placeholder_map[name] = {
                    "name": name,
                    "locations": set(),
                    "count": 0,
                }
            placeholder_map[name]["locations"].add(location)
            placeholder_map[name]["count"] += 1
        
        # Extract from paragraphs
        for para in doc.paragraphs:
            for name in self.extract_from_text(para.text):
                add_placeholder(name, "paragraph")
        
        # Extract from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for para in cell.paragraphs:
                        for name in self.extract_from_text(para.text):
                            add_placeholder(name, "table")
        
        # Extract from headers and footers
        for section in doc.sections:
            # Header
            if section.header:
                for para in section.header.paragraphs:
                    for name in self.extract_from_text(para.text):
                        add_placeholder(name, "header")
            
            # Footer
            if section.footer:
                for para in section.footer.paragraphs:
                    for name in self.extract_from_text(para.text):
                        add_placeholder(name, "footer")
        
        # Convert to list format
        placeholders = [
            {
                "name": info["name"],
                "location": ", ".join(sorted(info["locations"])),
                "count": info["count"],
            }
            for info in placeholder_map.values()
        ]
        
        # Sort by name
        placeholders.sort(key=lambda x: x["name"])
        
        logger.info(
            "Placeholders extracted",
            count=len(placeholders),
            total_occurrences=sum(p["count"] for p in placeholders),
        )
        
        return placeholders
    
    async def get_placeholder_names(self, file_path: str) -> List[str]:
        """Get just the placeholder names from a template."""
        placeholders = await self.extract_placeholders(file_path)
        return [p["name"] for p in placeholders]
