"""
Unit Tests for M010 - Quality Checker Module
"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from level3.M010_quality_checker.logic import QualityChecker, QualityCheckResult, create_module
from shared.types import ProcessingStatus, QualityLevel


class TestQualityChecker:
    """Test suite for QualityChecker class"""
    
    @pytest.fixture
    def checker(self):
        return create_module(mock_mode=True, log_level="ERROR")
    
    @pytest.fixture
    def valid_metadata(self):
        return {
            "paper_id": "test_001",
            "title": "Machine Learning for Healthcare",
            "authors": [{"name": "John Smith", "affiliation": "University"}],
            "abstract": "This is a comprehensive abstract about machine learning applications in healthcare and medicine.",
            "keywords": ["machine learning", "healthcare"]
        }
    
    @pytest.fixture
    def incomplete_metadata(self):
        return {
            "paper_id": "test_002",
            "title": "Short",
            "authors": []
        }
    
    # Initialization Tests
    def test_module_initialization(self, checker):
        assert checker.MODULE_ID == "M010"
        assert checker.MODULE_NAME == "Quality Checker"
    
    # Basic Quality Check Tests
    def test_basic_quality_check_complete(self, checker, valid_metadata):
        report = checker._basic_quality_check(valid_metadata)
        
        assert report.overall_score >= 0.8
        assert report.quality_level == QualityLevel.HIGH
        assert report.passed is True
    
    def test_basic_quality_check_incomplete(self, checker, incomplete_metadata):
        report = checker._basic_quality_check(incomplete_metadata)
        
        assert report.overall_score < 0.5
        assert report.quality_level == QualityLevel.LOW
        assert len(report.issues) > 0
    
    def test_basic_quality_check_empty(self, checker):
        report = checker._basic_quality_check({})
        
        assert report.overall_score == 0.0
        assert report.passed is False
    
    # Process Method Tests
    def test_process_valid_metadata(self, checker, valid_metadata):
        output = checker.process(valid_metadata)
        
        assert output.module_id == "M010"
        assert output.status == ProcessingStatus.COMPLETED
        assert "quality_report" in output.result
    
    def test_process_empty_metadata(self, checker):
        output = checker.process({})
        
        # Empty metadata should fail (no data to check)
        assert output.status == ProcessingStatus.FAILED
    
    def test_process_none_metadata(self, checker):
        result = checker.check_quality(None)
        
        assert result.success is False
        assert "No metadata" in result.errors[0]
    
    # Quality Level Tests
    def test_quality_levels_mapping(self, checker):
        high_metadata = {
            "title": "Complete Paper Title",
            "authors": [{"name": "Author"}],
            "abstract": "A sufficiently long abstract that meets the minimum length requirements for quality assessment."
        }
        low_metadata = {"title": ""}
        
        high_report = checker._basic_quality_check(high_metadata)
        low_report = checker._basic_quality_check(low_metadata)
        
        assert high_report.quality_level in [QualityLevel.HIGH, QualityLevel.MEDIUM]
        assert low_report.quality_level == QualityLevel.LOW
    
    # Report Building Tests
    def test_build_report_from_parsed(self, checker):
        parsed = {
            "overall_score": 0.85,
            "quality_level": "high",
            "completeness_score": 0.9,
            "accuracy_score": 0.8,
            "issues": ["Minor issue"],
            "suggestions": ["Consider adding DOI"],
            "passed": True
        }
        
        report = checker._build_report(parsed)
        
        assert report.overall_score == 0.85
        assert report.quality_level == QualityLevel.HIGH
        assert report.passed is True
    
    def test_report_to_dict(self, checker, valid_metadata):
        output = checker.process(valid_metadata)
        report_dict = output.result.get("quality_report")
        
        assert isinstance(report_dict, dict)
        assert "overall_score" in report_dict
        assert "quality_level" in report_dict


class TestQualityCheckResult:
    """Test suite for QualityCheckResult dataclass"""
    
    def test_default_values(self):
        result = QualityCheckResult(success=True)
        assert result.report is None
        assert result.tokens_used == 0
        assert result.errors == []


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
