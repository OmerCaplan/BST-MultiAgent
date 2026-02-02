"""
M007 - Storage Coordinator
Level: 2 (Coordinator)
Parent: M003 (Output Manager)
Children: M014 (Database Writer), M015 (Report Generator)

Coordinates database storage and report generation.
"""

import sys
from pathlib import Path
from typing import Optional, Dict, Any, List

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.types import ProcessingStatus, ProcessingMetrics, ModuleOutput
from shared.logger import get_logger
from shared.utils import Timer, generate_id
from level3.M014_database_writer.logic import DatabaseWriter
from level3.M015_report_generator.logic import ReportGenerator


class StorageCoordinator:
    MODULE_ID = "M007"
    MODULE_NAME = "Storage Coordinator"
    
    def __init__(self, mock_mode: bool = True, db_path: str = "paper_analysis.db", log_level: str = "INFO"):
        self.logger = get_logger(self.MODULE_ID, level=log_level)
        self.metrics = ProcessingMetrics(module_id=self.MODULE_ID)
        
        self.database_writer = DatabaseWriter(db_path=db_path, log_level=log_level)
        self.report_generator = ReportGenerator(mock_mode=mock_mode, log_level=log_level)
    
    def process(self, paper_data: Dict[str, Any]) -> ModuleOutput:
        task_id = generate_id("task")
        paper_id = paper_data.get("paper_id", generate_id("paper"))
        self.logger.start_operation(f"Storage coordination: {paper_id}")
        
        with Timer() as timer:
            # Step 1: Write to database
            db_result = self.database_writer.process(paper_data)
            
            # Step 2: Generate report
            report_result = self.report_generator.process(paper_data)
            
            # Combine results
            combined_result = {
                "paper_id": paper_id,
                "records_written": db_result.result.get("records_written", {}),
                "report_content": report_result.result.get("report_content", ""),
                "report_format": report_result.result.get("report_format", "markdown"),
                "tokens_used": report_result.result.get("tokens_used", 0),
            }
        
        self.metrics.duration_seconds = timer.duration_seconds
        self.metrics.tokens_used = combined_result.get("tokens_used", 0)
        self.metrics.items_processed = 1
        
        all_errors = db_result.errors + report_result.errors
        success = db_result.status == ProcessingStatus.COMPLETED
        
        output = ModuleOutput(
            task_id=task_id,
            module_id=self.MODULE_ID,
            status=ProcessingStatus.COMPLETED if success else ProcessingStatus.FAILED,
            result=combined_result,
            metrics=self.metrics,
            errors=all_errors,
        )
        
        self.logger.end_operation(f"Storage coordination: {paper_id}", success=success)
        return output


def create_module(mock_mode: bool = True, db_path: str = "paper_analysis.db", **kwargs) -> StorageCoordinator:
    return StorageCoordinator(mock_mode=mock_mode, db_path=db_path, **kwargs)
