"""
Unit Tests for M013 - Topic Extractor Module
"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from level3.M013_topic_extractor.logic import TopicExtractor, create_module
from shared.types import ProcessingStatus


class TestTopicExtractor:
    @pytest.fixture
    def extractor(self):
        return create_module(mock_mode=True, log_level="ERROR")
    
    @pytest.fixture
    def sample_text(self):
        return """
        This paper explores machine learning applications in natural language processing.
        We focus on transformer architectures and attention mechanisms for text classification.
        Our experiments demonstrate improved accuracy on sentiment analysis benchmarks.
        Key contributions include novel preprocessing techniques and ensemble methods.
        """
    
    def test_module_initialization(self, extractor):
        assert extractor.MODULE_ID == "M013"
        assert extractor.MODULE_NAME == "Topic Extractor"
    
    def test_extract_topics_success(self, extractor, sample_text):
        result = extractor.extract_topics(sample_text)
        assert result.success is True
        assert len(result.topics) > 0
    
    def test_extract_topics_short_text(self, extractor):
        result = extractor.extract_topics("Short")
        assert result.success is False
    
    def test_process_returns_output(self, extractor, sample_text):
        output = extractor.process(sample_text)
        assert output.module_id == "M013"
        assert output.status == ProcessingStatus.COMPLETED
        assert "topics" in output.result
        assert "main_theme" in output.result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
