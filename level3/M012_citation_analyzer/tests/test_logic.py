"""
Unit Tests for M012 - Citation Analyzer Module
"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from level3.M012_citation_analyzer.logic import CitationAnalyzer, create_module
from shared.types import ProcessingStatus


class TestCitationAnalyzer:
    @pytest.fixture
    def analyzer(self):
        return create_module(mock_mode=True, log_level="ERROR")
    
    @pytest.fixture
    def sample_text(self):
        return """
        Introduction: Previous work by Smith et al. (2022) demonstrated the effectiveness
        of deep learning. Johnson (2021) provided foundational methods. Our approach builds
        on these established techniques (Brown & White, 2020).
        
        References:
        [1] Smith, J., Doe, J. (2022). Deep Learning Advances. Journal of AI.
        [2] Johnson, A. (2021). Foundational Methods. Conference on ML.
        [3] Brown, B., White, W. (2020). Established Techniques. AI Review.
        """
    
    def test_module_initialization(self, analyzer):
        assert analyzer.MODULE_ID == "M012"
        assert analyzer.MODULE_NAME == "Citation Analyzer"
    
    def test_analyze_citations_success(self, analyzer, sample_text):
        result = analyzer.analyze_citations(sample_text, "paper_001")
        assert result.success is True
        assert len(result.citations) > 0
    
    def test_analyze_citations_short_text(self, analyzer):
        result = analyzer.analyze_citations("Short", "paper_001")
        assert result.success is False
    
    def test_process_returns_output(self, analyzer, sample_text):
        output = analyzer.process(sample_text)
        assert output.module_id == "M012"
        assert output.status == ProcessingStatus.COMPLETED
        assert "citations" in output.result
        assert "citation_count" in output.result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
