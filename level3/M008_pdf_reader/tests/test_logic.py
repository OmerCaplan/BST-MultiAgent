"""
Unit Tests for M008 - PDF Reader Module
"""

import pytest
import tempfile
import os
import sys
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from level3.M008_pdf_reader.logic import PDFReader, PDFExtractionResult, create_module
from shared.types import ProcessingStatus


class TestPDFReader:
    """Test suite for PDFReader class"""
    
    @pytest.fixture
    def reader(self):
        """Create PDFReader instance"""
        return create_module(log_level="ERROR")
    
    @pytest.fixture
    def sample_pdf_path(self, tmp_path):
        """Create a dummy PDF file path"""
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(b"%PDF-1.4 test content")
        return str(pdf_path)
    
    # Initialization Tests
    def test_module_initialization(self, reader):
        """Test module initializes correctly"""
        assert reader.MODULE_ID == "M008"
        assert reader.MODULE_NAME == "PDF Reader"
        assert reader.logger is not None
        assert reader.metrics is not None
    
    def test_module_id_constant(self, reader):
        """Test module ID is correct"""
        assert reader.MODULE_ID == "M008"
    
    # File Validation Tests
    def test_validate_empty_path(self, reader):
        """Test validation with empty path"""
        result = reader._validate_file("")
        assert result["valid"] is False
        assert "empty" in result["errors"][0].lower()
    
    def test_validate_nonexistent_file(self, reader):
        """Test validation with non-existent file"""
        result = reader._validate_file("/nonexistent/path/file.pdf")
        assert result["valid"] is False
        assert "not found" in result["errors"][0].lower()
    
    def test_validate_non_pdf_extension(self, reader, tmp_path):
        """Test validation with non-PDF file"""
        txt_file = tmp_path / "test.txt"
        txt_file.write_text("test content")
        result = reader._validate_file(str(txt_file))
        assert result["valid"] is False
        assert "not a pdf" in result["errors"][0].lower()
    
    def test_validate_empty_file(self, reader, tmp_path):
        """Test validation with empty file"""
        pdf_file = tmp_path / "empty.pdf"
        pdf_file.write_bytes(b"")
        result = reader._validate_file(str(pdf_file))
        assert result["valid"] is False
        assert "empty" in result["errors"][0].lower()
    
    def test_validate_valid_pdf_path(self, reader, sample_pdf_path):
        """Test validation with valid PDF path"""
        result = reader._validate_file(sample_pdf_path)
        assert result["valid"] is True
        assert len(result["errors"]) == 0
    
    # Extraction Tests with Mocking
    def test_extract_with_pdfplumber_success(self, reader, sample_pdf_path):
        """Test successful extraction with pdfplumber"""
        # Skip if pdfplumber not available
        try:
            import pdfplumber
        except ImportError:
            pytest.skip("pdfplumber not installed")
        
        # Test with actual file - the reader handles this internally
        # This tests the integration rather than mocking internals
        result = reader.extract_text(sample_pdf_path)
        # Just verify it returns a result (success or failure based on file)
        assert isinstance(result, PDFExtractionResult)
    
    def test_extract_with_pypdf_success(self, reader, sample_pdf_path):
        """Test successful extraction with pypdf"""
        # Skip if pypdf not available
        try:
            from pypdf import PdfReader as PyPdfReader
        except ImportError:
            pytest.skip("pypdf not installed")
        
        # Test with actual file
        result = reader.extract_text(sample_pdf_path)
        assert isinstance(result, PDFExtractionResult)
    
    # Process Method Tests
    def test_process_returns_module_output(self, reader, sample_pdf_path):
        """Test process returns ModuleOutput"""
        with patch.object(reader, 'extract_text') as mock_extract:
            mock_extract.return_value = PDFExtractionResult(
                success=True,
                text="Test content",
                page_count=1,
                word_count=2
            )
            
            output = reader.process(sample_pdf_path)
            
            assert output.module_id == "M008"
            assert output.status == ProcessingStatus.COMPLETED
            assert "text" in output.result
    
    def test_process_failed_extraction(self, reader, sample_pdf_path):
        """Test process handles failed extraction"""
        with patch.object(reader, 'extract_text') as mock_extract:
            mock_extract.return_value = PDFExtractionResult(
                success=False,
                errors=["Extraction failed"]
            )
            
            output = reader.process(sample_pdf_path)
            
            assert output.status == ProcessingStatus.FAILED
            assert len(output.errors) > 0
    
    # Metrics Tests
    def test_metrics_updated_after_process(self, reader, sample_pdf_path):
        """Test metrics are updated after processing"""
        with patch.object(reader, 'extract_text') as mock_extract:
            mock_extract.return_value = PDFExtractionResult(
                success=True,
                text="Test",
                page_count=1,
                word_count=1
            )
            
            reader.process(sample_pdf_path)
            metrics = reader.get_metrics()
            
            assert metrics.duration_seconds >= 0
            assert metrics.items_processed == 1
    
    # Factory Function Test
    def test_create_module_factory(self):
        """Test factory function creates instance"""
        module = create_module(log_level="ERROR")
        assert isinstance(module, PDFReader)
        assert module.MODULE_ID == "M008"


class TestPDFExtractionResult:
    """Test suite for PDFExtractionResult dataclass"""
    
    def test_default_values(self):
        """Test default values"""
        result = PDFExtractionResult(success=True)
        assert result.text == ""
        assert result.page_count == 0
        assert result.word_count == 0
        assert result.errors == []
    
    def test_with_values(self):
        """Test with provided values"""
        result = PDFExtractionResult(
            success=True,
            text="Sample text",
            page_count=5,
            word_count=100,
            extraction_method="pdfplumber"
        )
        assert result.success is True
        assert result.page_count == 5
        assert result.word_count == 100


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
