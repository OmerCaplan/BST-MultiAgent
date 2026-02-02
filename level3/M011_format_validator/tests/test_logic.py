"""
Unit Tests for M011 - Format Validator Module
"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from level3.M011_format_validator.logic import FormatValidator, FormatValidationResult, create_module
from shared.types import ProcessingStatus


class TestFormatValidator:
    @pytest.fixture
    def validator(self):
        return create_module(log_level="ERROR")
    
    @pytest.fixture
    def valid_metadata(self):
        return {
            "paper_id": "test_001",
            "title": "Valid Paper Title",
            "authors": [{"name": "John Smith"}],
            "abstract": "A sufficiently long abstract for testing.",
            "keywords": ["test"],
            "doi": "10.1234/example.2024"
        }
    
    def test_module_initialization(self, validator):
        assert validator.MODULE_ID == "M011"
        assert validator.MODULE_NAME == "Format Validator"
    
    def test_validate_valid_metadata(self, validator, valid_metadata):
        result = validator.validate_format(valid_metadata)
        assert result.success is True
        assert result.validation.is_valid is True
    
    def test_validate_missing_title(self, validator):
        metadata = {"authors": [{"name": "Test"}]}
        result = validator.validate_format(metadata)
        assert result.validation.is_valid is False
    
    def test_validate_missing_authors(self, validator):
        metadata = {"title": "Test Title"}
        result = validator.validate_format(metadata)
        assert result.validation.is_valid is False
    
    def test_validate_valid_doi(self, validator):
        assert validator._validate_doi("10.1234/example.2024") is True
        assert validator._validate_doi("invalid") is False
    
    def test_validate_valid_year(self, validator):
        assert validator._validate_year("2024") is True
        assert validator._validate_year("invalid") is False
    
    def test_process_returns_output(self, validator, valid_metadata):
        output = validator.process(valid_metadata)
        assert output.module_id == "M011"
        assert output.status == ProcessingStatus.COMPLETED


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
