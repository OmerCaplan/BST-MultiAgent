"""
M003 - Output Manager
Level: 1 (Manager)
Parent: M001 (Orchestrator)
Children: M006 (Analysis Coordinator), M007 (Storage Coordinator)

Manages output processing: analysis and storage.
"""

import sys
from pathlib import Path
from typing import Optional, Dict, Any, List

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.types import ProcessingStatus, ProcessingMetrics, ModuleOutput
from shared.logger import get_logger
from shared.utils import Timer, generate_id
from level2.M006_analysis_coordinator.logic import AnalysisCoordinator
from level2.M007_storage_coordinator.logic import StorageCoordinator


class OutputManager:
    MODULE_ID = "M003"
    MODULE_NAME = "Output Manager"
    
    def __init__(self, mock_mode: bool = True, db_path: str = "paper_analysis.db", log_level: str = "INFO"):
        self.logger = get_logger(self.MODULE_ID, level=log_level)
        self.metrics = ProcessingMetrics(module_id=self.MODULE_ID)
        
        self.analysis_coordinator = AnalysisCoordinator(mock_mode=mock_mode, log_level=log_level)
        self.storage_coordinator = StorageCoordinator(mock_mode=mock_mode, db_path=db_path, log_level=log_level)
    
    def process(self, paper_data: Dict[str, Any]) -> ModuleOutput:
        task_id = generate_id("task")
        paper_id = paper_data.get("paper_id", generate_id("paper"))
        self.logger.start_operation(f"Output processing: {paper_id}")
        
        with Timer() as timer:
            # Step 1: Analyze content (citations, topics)
            analysis_result = self.analysis_coordinator.process(paper_data)
            
            # Merge analysis results
            paper_data["citations"] = analysis_result.result.get("citations", [])
            paper_data["topics"] = analysis_result.result.get("topics", [])
            paper_data["main_theme"] = analysis_result.result.get("main_theme", "")
            paper_data["research_areas"] = analysis_result.result.get("research_areas", [])
            
            # Step 2: Store and generate report
            storage_result = self.storage_coordinator.process(paper_data)
            
            # Add storage results
            paper_data["records_written"] = storage_result.result.get("records_written", {})
            paper_data["report_content"] = storage_result.result.get("report_content", "")
            
            tokens_used = (
                analysis_result.result.get("tokens_used", 0) +
                storage_result.result.get("tokens_used", 0) +
                paper_data.get("total_tokens_used", 0)
            )
            paper_data["total_tokens_used"] = tokens_used
        
        self.metrics.duration_seconds = timer.duration_seconds
        self.metrics.tokens_used = tokens_used
        self.metrics.items_processed = 1
        
        all_errors = analysis_result.errors + storage_result.errors
        success = storage_result.status == ProcessingStatus.COMPLETED
        
        output = ModuleOutput(
            task_id=task_id,
            module_id=self.MODULE_ID,
            status=ProcessingStatus.COMPLETED if success else ProcessingStatus.FAILED,
            result=paper_data,
            metrics=self.metrics,
            errors=all_errors,
        )
        
        self.logger.end_operation(f"Output processing: {paper_id}", success=success)
        return output


def create_module(mock_mode: bool = True, db_path: str = "paper_analysis.db", **kwargs) -> OutputManager:
    return OutputManager(mock_mode=mock_mode, db_path=db_path, **kwargs)
