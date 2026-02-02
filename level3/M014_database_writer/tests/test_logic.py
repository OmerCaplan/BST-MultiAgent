"""
Unit Tests for M014 - Database Writer Module
"""

import pytest
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from level3.M014_database_writer.logic import DatabaseWriter, create_module
from shared.types import ProcessingStatus


class TestDatabaseWriter:
    @pytest.fixture
    def writer(self, tmp_path):
        db_path = str(tmp_path / "test.db")
        return create_module(db_path=db_path, log_level="ERROR")
    
    @pytest.fixture
    def sample_paper_data(self):
        return {
            "paper_id": "test_paper_001",
            "file_path": "/path/to/paper.pdf",
            "raw_text": "Sample paper text content",
            "metadata": {
                "title": "Test Paper Title",
                "authors": [{"name": "John Smith", "affiliation": "University"}],
                "abstract": "This is the abstract.",
                "keywords": ["test", "paper"],
                "publication_date": "2024",
                "word_count": 1000
            },
            "citations": [
                {"citation_id": "cite_001", "title": "Cited Work", "year": 2023}
            ],
            "topics": [
                {"topic_id": "topic_001", "name": "Machine Learning", "confidence": 0.9}
            ],
            "quality_score": 0.85,
            "quality_level": "high",
            "is_valid": True
        }
    
    def test_module_initialization(self, writer):
        assert writer.MODULE_ID == "M014"
        assert writer.MODULE_NAME == "Database Writer"
    
    def test_write_paper_data_success(self, writer, sample_paper_data):
        result = writer.write_paper_data(sample_paper_data)
        assert result.success is True
        assert result.records_written["papers"] == 1
        assert result.records_written["authors"] > 0
    
    def test_process_returns_output(self, writer, sample_paper_data):
        output = writer.process(sample_paper_data)
        assert output.module_id == "M014"
        assert output.status == ProcessingStatus.COMPLETED
        assert "records_written" in output.result
    
    def test_get_statistics(self, writer, sample_paper_data):
        writer.write_paper_data(sample_paper_data)
        stats = writer.get_statistics()
        assert stats["total_papers"] == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
