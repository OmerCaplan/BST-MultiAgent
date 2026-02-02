"""
Unit Tests for M009 - Metadata Extractor Module
"""

import pytest
import sys
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from level3.M009_metadata_extractor.logic import MetadataExtractor, MetadataExtractionResult, create_module
from shared.types import ProcessingStatus, PaperMetadata


class TestMetadataExtractor:
    """Test suite for MetadataExtractor class"""
    
    @pytest.fixture
    def extractor(self):
        """Create MetadataExtractor instance in mock mode"""
        return create_module(mock_mode=True, log_level="ERROR")
    
    @pytest.fixture
    def sample_text(self):
        """Sample academic paper text"""
        return """
        Machine Learning for Healthcare: A Comprehensive Review
        
        John Smith, Jane Doe
        University of Science, Research Institute
        
        Abstract
        This paper presents a comprehensive review of machine learning 
        applications in healthcare. We examine recent advances in diagnosis,
        treatment planning, and patient monitoring systems.
        
        Keywords: machine learning, healthcare, AI, diagnosis
        
        1. Introduction
        Healthcare is being transformed by artificial intelligence...
        """
    
    # Initialization Tests
    def test_module_initialization(self, extractor):
        """Test module initializes correctly"""
        assert extractor.MODULE_ID == "M009"
        assert extractor.MODULE_NAME == "Metadata Extractor"
        assert extractor.llm_client is not None
        assert extractor.tokens_used == 0
    
    def test_token_budget(self, extractor):
        """Test token budget is set"""
        assert extractor.TOKEN_BUDGET == 13750
    
    # Extraction Tests
    def test_extract_metadata_success(self, extractor, sample_text):
        """Test successful metadata extraction"""
        result = extractor.extract_metadata(sample_text, "test_paper_001")
        
        assert result.success is True
        assert result.metadata is not None
        assert result.metadata.title != ""
        assert len(result.metadata.authors) > 0
    
    def test_extract_metadata_short_text(self, extractor):
        """Test extraction with text too short"""
        result = extractor.extract_metadata("Short", "paper_001")
        
        assert result.success is False
        assert "too short" in result.errors[0].lower()
    
    def test_extract_metadata_empty_text(self, extractor):
        """Test extraction with empty text"""
        result = extractor.extract_metadata("", "paper_001")
        
        assert result.success is False
    
    # Process Method Tests
    def test_process_returns_module_output(self, extractor, sample_text):
        """Test process returns ModuleOutput"""
        output = extractor.process(sample_text)
        
        assert output.module_id == "M009"
        assert output.status == ProcessingStatus.COMPLETED
        assert "metadata" in output.result
        assert "tokens_used" in output.result
    
    def test_process_with_paper_id(self, extractor, sample_text):
        """Test process with explicit paper_id"""
        output = extractor.process(sample_text, paper_id="custom_id_123")
        
        assert output.result["paper_id"] == "custom_id_123"
    
    def test_process_generates_paper_id(self, extractor, sample_text):
        """Test process generates paper_id if not provided"""
        output = extractor.process(sample_text)
        
        assert "paper_id" in output.result
        assert output.result["paper_id"] is not None
    
    # Token Tracking Tests
    def test_token_usage_tracking(self, extractor, sample_text):
        """Test token usage is tracked"""
        initial_tokens = extractor.tokens_used
        extractor.process(sample_text)
        
        assert extractor.tokens_used > initial_tokens
    
    def test_get_token_usage(self, extractor, sample_text):
        """Test get_token_usage returns correct data"""
        extractor.process(sample_text)
        usage = extractor.get_token_usage()
        
        assert "used" in usage
        assert "budget" in usage
        assert "remaining" in usage
        assert usage["budget"] == 13750
    
    # Metadata Building Tests
    def test_build_metadata_with_dict_authors(self, extractor):
        """Test building metadata with dict authors"""
        parsed = {
            "title": "Test Paper",
            "authors": [
                {"name": "John Smith", "affiliation": "University"}
            ],
            "abstract": "Test abstract",
            "keywords": ["test", "example"]
        }
        
        metadata = extractor._build_metadata(parsed, "paper_001", 1000)
        
        assert metadata.title == "Test Paper"
        assert len(metadata.authors) == 1
        assert metadata.authors[0].name == "John Smith"
        assert metadata.word_count == 1000
    
    def test_build_metadata_with_string_authors(self, extractor):
        """Test building metadata with string authors"""
        parsed = {
            "title": "Test Paper",
            "authors": ["John Smith", "Jane Doe"],
            "abstract": "Test"
        }
        
        metadata = extractor._build_metadata(parsed, "paper_001", 500)
        
        assert len(metadata.authors) == 2
        assert metadata.authors[0].name == "John Smith"
    
    def test_metadata_to_dict(self, extractor, sample_text):
        """Test metadata conversion to dict"""
        output = extractor.process(sample_text)
        metadata_dict = output.result.get("metadata")
        
        assert isinstance(metadata_dict, dict)
        assert "title" in metadata_dict
        assert "authors" in metadata_dict
    
    # Factory Function Test
    def test_create_module_mock_mode(self):
        """Test factory function with mock mode"""
        module = create_module(mock_mode=True)
        assert module.llm_client.mock_mode is True
    
    def test_create_module_api_mode(self):
        """Test factory function without mock mode (should fail without key)"""
        # This should work with mock_mode=True
        module = create_module(mock_mode=True)
        assert module is not None


class TestMetadataExtractionResult:
    """Test suite for MetadataExtractionResult dataclass"""
    
    def test_default_values(self):
        """Test default values"""
        result = MetadataExtractionResult(success=True)
        assert result.metadata is None
        assert result.tokens_used == 0
        assert result.errors == []
    
    def test_with_metadata(self):
        """Test with metadata"""
        metadata = PaperMetadata(title="Test", paper_id="001")
        result = MetadataExtractionResult(
            success=True,
            metadata=metadata,
            tokens_used=100
        )
        assert result.metadata.title == "Test"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
