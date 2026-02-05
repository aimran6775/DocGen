"""
Excel Parser Service

Handles parsing and schema extraction from Excel files.
"""
import re
from typing import Any, Dict, List
import pandas as pd
import structlog

logger = structlog.get_logger()


class ExcelParserService:
    """Service for parsing Excel files and extracting schema information."""
    
    def normalize_column_name(self, name: str) -> str:
        """
        Normalize column name to snake_case.
        
        Examples:
            "Company Name" -> "company_name"
            "firstName" -> "first_name"
            "TOTAL_AMOUNT" -> "total_amount"
        """
        if not name:
            return ""
        
        # Convert to string and strip
        name = str(name).strip()
        
        # Replace special characters with underscore
        name = re.sub(r'[^a-zA-Z0-9]', '_', name)
        
        # Handle camelCase
        name = re.sub(r'([a-z])([A-Z])', r'\1_\2', name)
        
        # Convert to lowercase
        name = name.lower()
        
        # Remove multiple underscores
        name = re.sub(r'_+', '_', name)
        
        # Remove leading/trailing underscores
        name = name.strip('_')
        
        return name
    
    def infer_column_type(self, series: pd.Series) -> str:
        """
        Infer the data type of a column.
        
        Returns: string, number, date, boolean
        """
        # Drop nulls for type inference
        non_null = series.dropna()
        
        if len(non_null) == 0:
            return "string"
        
        # Check pandas dtype
        dtype = series.dtype
        
        if pd.api.types.is_bool_dtype(dtype):
            return "boolean"
        
        if pd.api.types.is_numeric_dtype(dtype):
            return "number"
        
        if pd.api.types.is_datetime64_any_dtype(dtype):
            return "date"
        
        # Try to detect dates in string columns
        sample = non_null.head(10).astype(str)
        date_patterns = [
            r'\d{4}-\d{2}-\d{2}',  # YYYY-MM-DD
            r'\d{2}/\d{2}/\d{4}',  # MM/DD/YYYY
            r'\d{2}-\d{2}-\d{4}',  # DD-MM-YYYY
        ]
        
        for pattern in date_patterns:
            if sample.str.match(pattern).all():
                return "date"
        
        return "string"
    
    def get_sample_value(self, series: pd.Series) -> str:
        """Get a sample value from the column for preview."""
        non_null = series.dropna()
        if len(non_null) == 0:
            return ""
        
        sample = str(non_null.iloc[0])
        # Truncate long values
        if len(sample) > 100:
            sample = sample[:100] + "..."
        
        return sample
    
    async def parse_schema(self, file_path: str) -> Dict[str, Any]:
        """
        Parse Excel file and extract schema information.
        
        Returns:
            {
                "sheet_name": str,
                "sheet_count": int,
                "row_count": int,
                "columns": [...],
                "null_counts": {...}
            }
        """
        logger.info("Parsing Excel file", file_path=file_path)
        
        # Read Excel file
        try:
            # Get sheet names
            xl = pd.ExcelFile(file_path)
            sheet_names = xl.sheet_names
            sheet_count = len(sheet_names)
            
            # Read first sheet
            df = pd.read_excel(file_path, sheet_name=0)
            sheet_name = sheet_names[0] if sheet_names else "Sheet1"
            
        except Exception as e:
            logger.error("Failed to parse Excel", error=str(e))
            raise ValueError(f"Failed to parse Excel file: {str(e)}")
        
        # Extract column information
        columns: List[Dict[str, Any]] = []
        null_counts: Dict[str, int] = {}
        
        for col in df.columns:
            col_name = str(col)
            normalized = self.normalize_column_name(col_name)
            col_type = self.infer_column_type(df[col])
            sample = self.get_sample_value(df[col])
            null_count = int(df[col].isna().sum())
            
            columns.append({
                "name": col_name,
                "normalized": normalized,
                "type": col_type,
                "sample": sample,
                "null_count": null_count,
            })
            
            null_counts[col_name] = null_count
        
        result = {
            "sheet_name": sheet_name,
            "sheet_count": sheet_count,
            "row_count": len(df),
            "columns": columns,
            "null_counts": null_counts,
        }
        
        logger.info(
            "Excel parsed successfully",
            rows=len(df),
            columns=len(columns),
        )
        
        return result
    
    async def read_data(self, file_path: str, row_indices: List[int] = None) -> List[Dict[str, Any]]:
        """
        Read Excel data rows.
        
        Args:
            file_path: Path to Excel file
            row_indices: Optional list of row indices to read
            
        Returns:
            List of dictionaries, one per row
        """
        df = pd.read_excel(file_path, sheet_name=0)
        
        if row_indices is not None:
            df = df.iloc[row_indices]
        
        # Convert to list of dicts, handling NaN values
        records = df.fillna("").to_dict(orient="records")
        
        return records
