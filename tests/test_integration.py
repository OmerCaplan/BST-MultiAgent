"""
Integration Tests for BST Multi-Agent System
Tests end-to-end processing pipeline.
"""

import pytest
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.types import ProcessingStatus
from shared.config import configure_for_testing


class TestIntegration:
    """Integration tests for the complete system"""
    
    @pytest.fixture(autouse=True)
    def setup(self):
        """Configure for testing"""
        configure_for_testing()
    
    @pytest.fixture
    def sample_text(self):
        return """
        Deep Learning for Natural Language Processing: A Survey
        
        John Smith, Jane Doe, Bob Johnson
        University of AI Research
        
        Abstract
        This paper presents a comprehensive survey of deep learning techniques
        applied to natural language processing. We review recent advances in
        transformer architectures, attention mechanisms, and pre-trained models.
        
        Keywords: deep learning, NLP, transformers, attention
        
        1. Introduction
        Natural language processing has been revolutionized by deep learning...
        
        References
        [1] Vaswani et al. (2017). Attention Is All You Need. NeurIPS.
        [2] Devlin et al. (2019). BERT: Pre-training. ACL.
        """
    
    def test_metadata_extraction_pipeline(self, sample_text):
        """Test M008 -> M009 pipeline simulation"""
        from level3.M009_metadata_extractor.logic import create_module
        
        extractor = create_module(mock_mode=True)
        result = extractor.process(sample_text)
        
        assert result.status == ProcessingStatus.COMPLETED
        assert result.result.get("metadata") is not None
        metadata = result.result["metadata"]
        assert metadata.get("title") != ""
        assert len(metadata.get("authors", [])) > 0
    
    def test_validation_pipeline(self, sample_text):
        """Test M010 + M011 validation"""
        from level3.M009_metadata_extractor.logic import create_module as create_extractor
        from level3.M010_quality_checker.logic import create_module as create_checker
        from level3.M011_format_validator.logic import create_module as create_validator
        
        # Extract metadata
        extractor = create_extractor(mock_mode=True)
        extraction_result = extractor.process(sample_text)
        metadata = extraction_result.result.get("metadata", {})
        
        # Check quality
        checker = create_checker(mock_mode=True)
        quality_result = checker.process(metadata)
        assert quality_result.status == ProcessingStatus.COMPLETED
        
        # Validate format
        validator = create_validator()
        validation_result = validator.process(metadata)
        assert validation_result.status == ProcessingStatus.COMPLETED
    
    def test_analysis_pipeline(self, sample_text):
        """Test M012 + M013 analysis"""
        from level3.M012_citation_analyzer.logic import create_module as create_citation
        from level3.M013_topic_extractor.logic import create_module as create_topic
        
        # Analyze citations
        citation_analyzer = create_citation(mock_mode=True)
        citation_result = citation_analyzer.process(sample_text)
        assert citation_result.status == ProcessingStatus.COMPLETED
        assert citation_result.result.get("citation_count", 0) >= 0
        
        # Extract topics
        topic_extractor = create_topic(mock_mode=True)
        topic_result = topic_extractor.process(sample_text)
        assert topic_result.status == ProcessingStatus.COMPLETED
        assert topic_result.result.get("topic_count", 0) >= 0
    
    def test_storage_pipeline(self, sample_text, tmp_path):
        """Test M014 + M015 storage"""
        from level3.M014_database_writer.logic import create_module as create_writer
        from level3.M015_report_generator.logic import create_module as create_report
        
        db_path = str(tmp_path / "test.db")
        
        # Prepare paper data
        paper_data = {
            "paper_id": "test_001",
            "metadata": {
                "title": "Test Paper",
                "authors": [{"name": "Test Author"}],
                "abstract": "Test abstract content."
            },
            "citations": [],
            "topics": [],
            "quality_score": 0.8,
            "is_valid": True
        }
        
        # Write to database
        writer = create_writer(db_path=db_path)
        write_result = writer.process(paper_data)
        assert write_result.status == ProcessingStatus.COMPLETED
        
        # Generate report
        reporter = create_report(mock_mode=True)
        report_result = reporter.process(paper_data)
        assert report_result.status == ProcessingStatus.COMPLETED
        assert len(report_result.result.get("report_content", "")) > 0
    
    def test_coordinator_level(self, sample_text):
        """Test Level 2 coordinator"""
        from level2.M006_analysis_coordinator.logic import create_module
        
        coordinator = create_module(mock_mode=True)
        paper_data = {"paper_id": "test_001", "raw_text": sample_text}
        
        result = coordinator.process(paper_data)
        
        assert result.status == ProcessingStatus.COMPLETED
        assert "citations" in result.result
        assert "topics" in result.result
    
    def test_full_pipeline_mock(self, sample_text, tmp_path):
        """Test complete pipeline with mock mode"""
        from level3.M009_metadata_extractor.logic import create_module as create_extractor
        from level3.M010_quality_checker.logic import create_module as create_checker
        from level3.M012_citation_analyzer.logic import create_module as create_citation
        from level3.M013_topic_extractor.logic import create_module as create_topic
        from level3.M014_database_writer.logic import create_module as create_writer
        from level3.M015_report_generator.logic import create_module as create_report
        
        db_path = str(tmp_path / "full_test.db")
        
        # Step 1: Extract metadata
        extractor = create_extractor(mock_mode=True)
        metadata_result = extractor.process(sample_text)
        metadata = metadata_result.result.get("metadata", {})
        
        # Step 2: Check quality
        checker = create_checker(mock_mode=True)
        quality_result = checker.process(metadata)
        quality_report = quality_result.result.get("quality_report", {})
        
        # Step 3: Analyze citations
        citation_analyzer = create_citation(mock_mode=True)
        citation_result = citation_analyzer.process(sample_text)
        
        # Step 4: Extract topics
        topic_extractor = create_topic(mock_mode=True)
        topic_result = topic_extractor.process(sample_text)
        
        # Step 5: Prepare complete data
        paper_data = {
            "paper_id": "integration_test_001",
            "raw_text": sample_text,
            "metadata": metadata,
            "quality_report": quality_report,
            "citations": citation_result.result.get("citations", []),
            "topics": topic_result.result.get("topics", []),
            "quality_score": quality_report.get("overall_score", 0),
            "is_valid": True
        }
        
        # Step 6: Store in database
        writer = create_writer(db_path=db_path)
        write_result = writer.process(paper_data)
        
        # Step 7: Generate report
        reporter = create_report(mock_mode=True)
        report_result = reporter.process(paper_data)
        
        # Verify all steps succeeded
        assert metadata_result.status == ProcessingStatus.COMPLETED
        assert quality_result.status == ProcessingStatus.COMPLETED
        assert citation_result.status == ProcessingStatus.COMPLETED
        assert topic_result.status == ProcessingStatus.COMPLETED
        assert write_result.status == ProcessingStatus.COMPLETED
        assert report_result.status == ProcessingStatus.COMPLETED
        
        # Verify database has data
        stats = writer.get_statistics()
        assert stats["total_papers"] == 1


class TestTokenTracking:
    """Test token budget tracking"""
    
    def test_token_accumulation(self):
        """Test tokens accumulate across calls"""
        from level3.M009_metadata_extractor.logic import create_module
        
        extractor = create_module(mock_mode=True)
        
        text = "A" * 500  # Minimum text
        
        extractor.process(text)
        tokens_after_1 = extractor.tokens_used
        
        extractor.process(text)
        tokens_after_2 = extractor.tokens_used
        
        assert tokens_after_2 > tokens_after_1
    
    def test_token_usage_reporting(self):
        """Test token usage is reported in output"""
        from level3.M012_citation_analyzer.logic import create_module
        
        analyzer = create_module(mock_mode=True)
        result = analyzer.process("Sample text " * 50)
        
        assert "tokens_used" in result.metrics.__dict__ or result.metrics.tokens_used >= 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
