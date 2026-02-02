"""
Unit Tests for M015 - Report Generator Module
"""

import pytest
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from level3.M015_report_generator.logic import ReportGenerator, create_module
from shared.types import ProcessingStatus


class TestReportGenerator:
    @pytest.fixture
    def generator(self):
        return create_module(mock_mode=True, log_level="ERROR")
    
    @pytest.fixture
    def sample_paper_data(self):
        return {
            "paper_id": "test_paper_001",
            "metadata": {
                "title": "Test Paper on Machine Learning",
                "authors": [{"name": "John Smith"}],
                "abstract": "This paper explores ML techniques.",
                "venue": "AI Conference 2024",
                "keywords": ["ML", "AI"]
            },
            "citations": [{"title": "Cited Work"}],
            "topics": [{"name": "Machine Learning"}],
            "quality_score": 0.85,
            "quality_level": "high",
            "is_valid": True
        }
    
    def test_module_initialization(self, generator):
        assert generator.MODULE_ID == "M015"
        assert generator.MODULE_NAME == "Report Generator"
    
    def test_generate_report_success(self, generator, sample_paper_data):
        result = generator.generate_report(sample_paper_data)
        assert result.success is True
        assert len(result.report_content) > 0
        assert result.report_format == "markdown"
    
    def test_generate_report_empty_data(self, generator):
        result = generator.generate_report({})
        # Empty data should fail
        assert result.success is False
    
    def test_process_returns_output(self, generator, sample_paper_data):
        output = generator.process(sample_paper_data)
        assert output.module_id == "M015"
        assert output.status == ProcessingStatus.COMPLETED
        assert "report_content" in output.result
    
    def test_template_report_contains_sections(self, generator, sample_paper_data):
        result = generator._generate_template_report(sample_paper_data)
        assert "Executive Summary" in result.report_content
        assert "Metadata" in result.report_content
        assert "Quality" in result.report_content
    
    def test_save_report(self, generator, tmp_path):
        output_path = str(tmp_path / "report.md")
        success = generator.save_report("# Test Report", output_path)
        assert success is True
        assert Path(output_path).exists()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
