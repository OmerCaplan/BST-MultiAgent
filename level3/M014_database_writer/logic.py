"""
M014 - Database Writer Module
Level: 3 (Worker/Leaf)
Parent: M007 (Storage Coordinator)

Writes processed data to SQLite database.
No LLM usage - database operations only.
"""

import sys
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.types import ProcessingStatus, ProcessingMetrics, ModuleOutput, PaperData
from shared.logger import get_logger
from shared.utils import Timer, generate_id, truncate_text
from level3.shared.db_schemas import DatabaseManager, get_database_manager


@dataclass
class DatabaseWriteResult:
    success: bool
    paper_id: str = ""
    records_written: Dict[str, int] = field(default_factory=dict)
    errors: List[str] = field(default_factory=list)


class DatabaseWriter:
    MODULE_ID = "M014"
    MODULE_NAME = "Database Writer"
    
    def __init__(self, db_path: str = "paper_analysis.db", log_level: str = "INFO"):
        self.logger = get_logger(self.MODULE_ID, level=log_level)
        self.db_manager = get_database_manager(db_path)
        self.metrics = ProcessingMetrics(module_id=self.MODULE_ID)
    
    def process(self, paper_data: Dict[str, Any]) -> ModuleOutput:
        task_id = generate_id("task")
        paper_id = paper_data.get("paper_id", generate_id("paper"))
        self.logger.start_operation(f"Database write: {paper_id}")
        
        with Timer() as timer:
            result = self.write_paper_data(paper_data)
        
        self.metrics.duration_seconds = timer.duration_seconds
        self.metrics.items_processed = sum(result.records_written.values())
        
        output = ModuleOutput(
            task_id=task_id,
            module_id=self.MODULE_ID,
            status=ProcessingStatus.COMPLETED if result.success else ProcessingStatus.FAILED,
            result={
                "paper_id": result.paper_id,
                "records_written": result.records_written,
            },
            metrics=self.metrics,
            errors=result.errors,
        )
        
        self.logger.end_operation(f"Database write: {paper_id}", success=result.success)
        self.logger.log_metrics(**result.records_written)
        return output
    
    def write_paper_data(self, paper_data: Dict[str, Any]) -> DatabaseWriteResult:
        records = {"papers": 0, "authors": 0, "keywords": 0, "citations": 0, "topics": 0}
        errors = []
        paper_id = paper_data.get("paper_id", generate_id("paper"))
        
        try:
            # Write main paper record
            metadata = paper_data.get("metadata", {})
            paper_record = {
                "paper_id": paper_id,
                "file_path": paper_data.get("file_path", ""),
                "file_hash": paper_data.get("file_hash", ""),
                "title": metadata.get("title", ""),
                "abstract": metadata.get("abstract", ""),
                "publication_date": metadata.get("publication_date"),
                "venue": metadata.get("venue"),
                "doi": metadata.get("doi"),
                "page_count": paper_data.get("page_count", 0),
                "word_count": metadata.get("word_count", 0),
                "raw_text_preview": truncate_text(paper_data.get("raw_text", ""), 500),
                "processing_status": paper_data.get("status", "completed"),
                "quality_score": paper_data.get("quality_score", 0.0),
                "quality_level": paper_data.get("quality_level", "unknown"),
                "is_valid": paper_data.get("is_valid", False),
            }
            
            self.db_manager.insert_paper(paper_record)
            records["papers"] = 1
            
            # Write authors
            authors = metadata.get("authors", [])
            if authors:
                records["authors"] = self.db_manager.insert_authors(paper_id, authors)
            
            # Write keywords
            keywords = metadata.get("keywords", [])
            if keywords:
                records["keywords"] = self.db_manager.insert_keywords(paper_id, keywords)
            
            # Write citations
            citations = paper_data.get("citations", [])
            if citations:
                records["citations"] = self.db_manager.insert_citations(paper_id, citations)
            
            # Write topics
            topics = paper_data.get("topics", [])
            if topics:
                records["topics"] = self.db_manager.insert_topics(paper_id, topics)
            
            # Write quality report
            quality_report = paper_data.get("quality_report")
            if quality_report:
                self.db_manager.insert_quality_report(paper_id, quality_report)
            
            # Write validation result
            validation_result = paper_data.get("validation_result")
            if validation_result:
                self.db_manager.insert_validation_result(paper_id, validation_result)
            
            return DatabaseWriteResult(success=True, paper_id=paper_id, records_written=records)
            
        except Exception as e:
            errors.append(f"Database error: {str(e)}")
            return DatabaseWriteResult(success=False, paper_id=paper_id, records_written=records, errors=errors)
    
    def get_statistics(self) -> Dict[str, Any]:
        return self.db_manager.get_statistics()


def create_module(db_path: str = "paper_analysis.db", **kwargs) -> DatabaseWriter:
    return DatabaseWriter(db_path=db_path, **kwargs)
