"""
OpenAI Service

Handles AI-powered mapping and validation using OpenAI API.
"""
import json
from typing import Any, Dict, List, Tuple
import structlog
from openai import AsyncOpenAI

from app.core.config import settings

logger = structlog.get_logger()


class OpenAIService:
    """Service for OpenAI API interactions."""
    
    def __init__(self):
        self.client = None
        if settings.OPENAI_API_KEY:
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL
    
    async def match_columns(
        self,
        placeholders: List[str],
        columns: List[Dict[str, Any]],
    ) -> Dict[str, Tuple[str, float]]:
        """
        Use AI to match placeholders to columns semantically.
        
        Returns: {placeholder: (column_name, confidence)}
        """
        if not self.client:
            return {}
        
        # Prepare column info for prompt
        column_info = [
            {
                "name": col.get("name"),
                "type": col.get("type", "string"),
                "sample": col.get("sample", ""),
            }
            for col in columns
        ]
        
        prompt = f"""You are a data mapping assistant. Match document template placeholders to Excel column names.

PLACEHOLDERS (template fields to fill):
{json.dumps(placeholders, indent=2)}

EXCEL COLUMNS (available data sources):
{json.dumps(column_info, indent=2)}

For each placeholder, find the best matching Excel column based on semantic meaning.
Consider synonyms, abbreviations, and context.

Return a JSON object where:
- Keys are placeholder names
- Values are objects with "column" (matching Excel column name or null) and "confidence" (0.0 to 1.0)

Example:
{{"customer_name": {{"column": "Client Name", "confidence": 0.9}}}}

Only return the JSON object, no other text."""

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a precise data mapping assistant. Always respond with valid JSON only."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.1,
                max_tokens=1000,
                response_format={"type": "json_object"},
            )
            
            content = response.choices[0].message.content
            result = json.loads(content)
            
            # Convert to expected format
            mapping = {}
            for placeholder, match in result.items():
                if isinstance(match, dict):
                    col = match.get("column")
                    conf = float(match.get("confidence", 0.8))
                    mapping[placeholder] = (col, conf)
            
            logger.info(
                "AI matching completed",
                matched=len(mapping),
                tokens=response.usage.total_tokens if response.usage else 0,
            )
            
            return mapping
            
        except Exception as e:
            logger.error("OpenAI API error", error=str(e))
            return {}
    
    async def validate_semantic(
        self,
        data_sample: List[Dict[str, Any]],
        mapping: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Use AI to perform semantic validation on data.
        
        Checks for:
        - Date consistency
        - Currency formats
        - Name structures
        - Logical contradictions
        
        Returns: {"errors": [...], "warnings": [...], "is_valid": bool}
        """
        if not self.client:
            return {"errors": [], "warnings": [], "is_valid": True}
        
        prompt = f"""Analyze this data sample for potential issues:

DATA SAMPLE (first 5 rows):
{json.dumps(data_sample[:5], indent=2, default=str)}

FIELD MAPPING:
{json.dumps(mapping, indent=2)}

Check for:
1. Date consistency (formats, logical order like start_date < end_date)
2. Currency/number format issues
3. Name structure problems (missing first/last name)
4. Logical contradictions
5. Missing required values

Return a JSON object with:
- "errors": array of critical issues (will block generation)
- "warnings": array of potential issues (won't block but should review)
- "is_valid": boolean (true if no errors)

Each error/warning should have: "code", "message", "field" (optional)

Example:
{{"errors": [], "warnings": [{{"code": "DATE_FORMAT", "message": "Inconsistent date formats", "field": "start_date"}}], "is_valid": true}}"""

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a data validation assistant. Always respond with valid JSON only."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.1,
                max_tokens=1000,
                response_format={"type": "json_object"},
            )
            
            content = response.choices[0].message.content
            result = json.loads(content)
            
            return {
                "errors": result.get("errors", []),
                "warnings": result.get("warnings", []),
                "is_valid": result.get("is_valid", True),
                "ai_validated": True,
                "ai_tokens_used": response.usage.total_tokens if response.usage else 0,
            }
            
        except Exception as e:
            logger.error("OpenAI validation error", error=str(e))
            return {"errors": [], "warnings": [], "is_valid": True}
