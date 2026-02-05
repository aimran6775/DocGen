"""
Tests for service classes
"""
import pytest
import os
import tempfile
from pathlib import Path

from app.services.excel_parser import ExcelParserService
from app.services.template_parser import TemplateParserService


class TestExcelParserService:
    """Tests for the Excel parser service."""
    
    @pytest.fixture
    def excel_service(self):
        return ExcelParserService()
    
    def test_parse_simple_excel(self, excel_service):
        """Test parsing a simple Excel file."""
        # Create a temporary Excel file
        import pandas as pd
        
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as f:
            df = pd.DataFrame({
                'Name': ['John Doe', 'Jane Smith'],
                'Email': ['john@example.com', 'jane@example.com'],
                'Amount': [100.50, 200.75]
            })
            df.to_excel(f.name, index=False)
            
            # Parse the file
            headers, rows = excel_service.parse(f.name)
            
            assert headers == ['Name', 'Email', 'Amount']
            assert len(rows) == 2
            assert rows[0]['Name'] == 'John Doe'
            assert rows[1]['Email'] == 'jane@example.com'
            
            # Cleanup
            os.unlink(f.name)
    
    def test_parse_empty_excel(self, excel_service):
        """Test parsing an empty Excel file."""
        import pandas as pd
        
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as f:
            df = pd.DataFrame()
            df.to_excel(f.name, index=False)
            
            headers, rows = excel_service.parse(f.name)
            
            assert headers == []
            assert rows == []
            
            os.unlink(f.name)
    
    def test_detect_columns(self, excel_service):
        """Test column detection."""
        import pandas as pd
        
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as f:
            df = pd.DataFrame({
                'First Name': ['John'],
                'Last Name': ['Doe'],
                'Date of Birth': ['1990-01-01']
            })
            df.to_excel(f.name, index=False)
            
            columns = excel_service.detect_columns(f.name)
            
            assert len(columns) == 3
            assert any(c['name'] == 'First Name' for c in columns)
            
            os.unlink(f.name)


class TestTemplateParserService:
    """Tests for the template parser service."""
    
    @pytest.fixture
    def template_service(self):
        return TemplateParserService()
    
    def test_extract_placeholders(self, template_service):
        """Test extracting placeholders from template."""
        from docx import Document
        
        with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as f:
            doc = Document()
            doc.add_paragraph("Hello {{name}}, your balance is {{amount}}")
            doc.add_paragraph("Account: {{account_number}}")
            doc.save(f.name)
            
            placeholders = template_service.extract_placeholders(f.name)
            
            assert 'name' in placeholders
            assert 'amount' in placeholders
            assert 'account_number' in placeholders
            
            os.unlink(f.name)
    
    def test_no_placeholders(self, template_service):
        """Test template with no placeholders."""
        from docx import Document
        
        with tempfile.NamedTemporaryFile(suffix='.docx', delete=False) as f:
            doc = Document()
            doc.add_paragraph("This is a plain document with no placeholders.")
            doc.save(f.name)
            
            placeholders = template_service.extract_placeholders(f.name)
            
            assert len(placeholders) == 0
            
            os.unlink(f.name)
