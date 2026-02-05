"""
Mapping Engine Service

Handles automatic mapping between Excel columns and template placeholders.
Uses heuristic matching first, then AI-assisted matching for unresolved fields.
"""
import re
from typing import Any, Dict, List, Optional, Tuple
import structlog
from difflib import SequenceMatcher

from app.core.config import settings
from app.services.openai_service import OpenAIService

logger = structlog.get_logger()


class MappingEngineService:
    """Service for generating column-to-placeholder mappings."""
    
    def __init__(self):
        self.openai_service = OpenAIService()
    
    def normalize(self, name: str) -> str:
        """Normalize a name for comparison."""
        if not name:
            return ""
        
        # Convert to lowercase
        name = str(name).lower()
        
        # Replace separators with space
        name = re.sub(r'[_\-\s]+', ' ', name)
        
        # Remove special characters
        name = re.sub(r'[^a-z0-9\s]', '', name)
        
        # Strip whitespace
        name = name.strip()
        
        return name
    
    def calculate_similarity(self, a: str, b: str) -> float:
        """Calculate similarity ratio between two strings."""
        return SequenceMatcher(None, a, b).ratio()
    
    def exact_match(
        self,
        placeholder: str,
        columns: List[Dict[str, Any]],
    ) -> Optional[Tuple[str, float]]:
        """
        Try exact string matching.
        
        Returns: (column_name, confidence) or None
        """
        placeholder_norm = self.normalize(placeholder)
        
        for col in columns:
            col_name = col.get("name", "")
            col_norm = col.get("normalized", self.normalize(col_name))
            
            # Exact match
            if placeholder_norm == col_norm:
                return (col_name, 1.0)
            
            # Match with original name
            if placeholder_norm == self.normalize(col_name):
                return (col_name, 1.0)
        
        return None
    
    def fuzzy_match(
        self,
        placeholder: str,
        columns: List[Dict[str, Any]],
        threshold: float = 0.7,
    ) -> Optional[Tuple[str, float]]:
        """
        Try fuzzy string matching.
        
        Returns: (column_name, confidence) or None
        """
        placeholder_norm = self.normalize(placeholder)
        best_match = None
        best_score = 0.0
        
        for col in columns:
            col_name = col.get("name", "")
            col_norm = col.get("normalized", self.normalize(col_name))
            
            # Calculate similarity
            score = max(
                self.calculate_similarity(placeholder_norm, col_norm),
                self.calculate_similarity(placeholder_norm, self.normalize(col_name)),
            )
            
            if score > best_score and score >= threshold:
                best_score = score
                best_match = col_name
        
        if best_match:
            return (best_match, best_score)
        
        return None
    
    def abbreviation_match(
        self,
        placeholder: str,
        columns: List[Dict[str, Any]],
    ) -> Optional[Tuple[str, float]]:
        """
        Try matching common abbreviations.
        
        Returns: (column_name, confidence) or None
        """
        # Common abbreviation mappings
        abbreviations = {
            "dob": ["date_of_birth", "dateofbirth", "birth_date", "birthdate"],
            "ssn": ["social_security", "social_security_number"],
            "addr": ["address"],
            "tel": ["telephone", "phone", "phone_number"],
            "ph": ["phone", "phone_number"],
            "co": ["company", "company_name"],
            "org": ["organization", "organisation"],
            "dept": ["department"],
            "mgr": ["manager"],
            "emp": ["employee"],
            "num": ["number"],
            "amt": ["amount"],
            "qty": ["quantity"],
            "desc": ["description"],
            "dt": ["date"],
        }
        
        placeholder_norm = self.normalize(placeholder)
        
        # Check if placeholder is an abbreviation
        for abbr, expansions in abbreviations.items():
            if abbr in placeholder_norm or placeholder_norm == abbr:
                for expansion in expansions:
                    for col in columns:
                        col_norm = self.normalize(col.get("name", ""))
                        if expansion in col_norm or col_norm == expansion:
                            return (col.get("name"), 0.85)
        
        # Check if column is an abbreviation
        for col in columns:
            col_norm = self.normalize(col.get("name", ""))
            for abbr, expansions in abbreviations.items():
                if abbr in col_norm or col_norm == abbr:
                    for expansion in expansions:
                        if expansion in placeholder_norm:
                            return (col.get("name"), 0.85)
        
        return None
    
    async def ai_match(
        self,
        unmapped_placeholders: List[str],
        columns: List[Dict[str, Any]],
    ) -> Dict[str, Tuple[str, float]]:
        """
        Use AI to match remaining unresolved placeholders.
        
        Returns: {placeholder: (column_name, confidence)}
        """
        if not unmapped_placeholders or not settings.OPENAI_API_KEY:
            return {}
        
        try:
            result = await self.openai_service.match_columns(
                placeholders=unmapped_placeholders,
                columns=columns,
            )
            return result
        except Exception as e:
            logger.warning("AI matching failed", error=str(e))
            return {}
    
    async def generate_mapping(
        self,
        placeholders: List[Dict[str, Any]],
        columns: List[Dict[str, Any]],
        use_ai: bool = True,
    ) -> Dict[str, Any]:
        """
        Generate complete mapping from placeholders to columns.
        
        Args:
            placeholders: List of placeholder dicts from template
            columns: List of column dicts from Excel
            use_ai: Whether to use AI for unresolved mappings
            
        Returns:
            {
                "mapping": {placeholder: {"column": col, "confidence": score, "method": method}},
                "confidence_scores": {placeholder: score},
                "average_confidence": int,
                "mapped_count": int,
                "unmapped_count": int,
                "ai_assisted": bool,
                "ai_tokens_used": int,
            }
        """
        logger.info(
            "Generating mapping",
            placeholders=len(placeholders),
            columns=len(columns),
        )
        
        mapping: Dict[str, Dict[str, Any]] = {}
        confidence_scores: Dict[str, float] = {}
        unmapped: List[str] = []
        
        # Get placeholder names
        placeholder_names = [p.get("name", "") for p in placeholders]
        
        # Try heuristic matching first
        for name in placeholder_names:
            matched = False
            
            # Try exact match
            result = self.exact_match(name, columns)
            if result:
                col, conf = result
                mapping[name] = {"column": col, "confidence": conf, "method": "exact"}
                confidence_scores[name] = conf
                matched = True
                continue
            
            # Try abbreviation match
            result = self.abbreviation_match(name, columns)
            if result:
                col, conf = result
                mapping[name] = {"column": col, "confidence": conf, "method": "abbreviation"}
                confidence_scores[name] = conf
                matched = True
                continue
            
            # Try fuzzy match
            result = self.fuzzy_match(name, columns)
            if result:
                col, conf = result
                mapping[name] = {"column": col, "confidence": conf, "method": "fuzzy"}
                confidence_scores[name] = conf
                matched = True
                continue
            
            if not matched:
                unmapped.append(name)
        
        # Try AI matching for remaining placeholders
        ai_assisted = False
        ai_tokens_used = 0
        
        if use_ai and unmapped and settings.OPENAI_API_KEY:
            ai_results = await self.ai_match(unmapped, columns)
            
            for name, (col, conf) in ai_results.items():
                if col:
                    mapping[name] = {"column": col, "confidence": conf, "method": "ai"}
                    confidence_scores[name] = conf
                    unmapped.remove(name)
                    ai_assisted = True
        
        # Mark remaining as unmapped
        for name in unmapped:
            mapping[name] = {"column": None, "confidence": 0.0, "method": "unmatched"}
            confidence_scores[name] = 0.0
        
        # Calculate statistics
        mapped_count = sum(1 for m in mapping.values() if m.get("column"))
        unmapped_count = len(placeholder_names) - mapped_count
        
        avg_confidence = 0
        if confidence_scores:
            avg_confidence = int(
                (sum(confidence_scores.values()) / len(confidence_scores)) * 100
            )
        
        result = {
            "mapping": mapping,
            "confidence_scores": {k: v for k, v in confidence_scores.items()},
            "average_confidence": avg_confidence,
            "mapped_count": mapped_count,
            "unmapped_count": unmapped_count,
            "ai_assisted": ai_assisted,
            "ai_tokens_used": ai_tokens_used,
        }
        
        logger.info(
            "Mapping generated",
            mapped=mapped_count,
            unmapped=unmapped_count,
            ai_assisted=ai_assisted,
        )
        
        return result
