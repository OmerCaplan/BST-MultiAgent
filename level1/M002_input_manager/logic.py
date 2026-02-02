"""
M002 - Input Manager
Level: 1 (Manager)
Parent: M001 (Orchestrator)
Children: M004 (Extraction Coordinator), M005 (Validation Coordinator)

Manages input processing: extraction and validation.
"""

import sys
from pathlib import Path
from typing import Optional, Dict, Any, List

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.types import ProcessingStatus, ProcessingMetrics, ModuleOutput
from shared.logger import get_logger
from shared.utils import Timer, generate_id
from level2.M004_extraction_coordinator.logic import ExtractionCoordinator
from level2.M005_validation_coordinator.logic import ValidationCoordinator


class InputManager:
    MODULE_ID = "M002"
    MODULE_NAME = "Input Manager"
    
    def __init__(self, mock_mode: bool = True, log_level: str = "INFO"):
        self.logger = get_logger(self.MODULE_ID, level=log_level)
        self.metrics = ProcessingMetrics(module_id=self.MODULE_ID)
        
        self.extraction_coordinator = ExtractionCoordinator(mock_mode=mock_mode, log_level=log_level)
        self.validation_coordinator = ValidationCoordinator(mock_mode=mock_mode, log_level=log_level)
    
    def process(self, file_path: str) -> ModuleOutput:
        task_id = generate_id("task")
        self.logger.start_operation(f"Input processing: {file_path}")
        
        with Timer() as timer:
            # Step 1: Extract content and metadata
            extraction_result = self.extraction_coordinator.process(file_path)
            
            if extraction_result.status != ProcessingStatus.COMPLETED:
                return self._create_failed_output(task_id, extraction_result.errors, timer)
            
            paper_data = extraction_result.result
            
            # Step 2: Validate extracted data
            validation_result = self.validation_coordinator.process(paper_data)
            
            # Merge validation results into paper data
            paper_data["validation_result"] = validation_result.result.get("validation_result")
            paper_data["is_valid"] = validation_result.result.get("is_valid", False)
            paper_data["quality_report"] = validation_result.result.get("quality_report")
            
            # Extract quality info
            quality_report = validation_result.result.get("quality_report", {})
            paper_data["quality_score"] = quality_report.get("overall_score", 0.0)
            paper_data["quality_level"] = quality_report.get("quality_level", "unknown")
            
            tokens_used = (
                extraction_result.result.get("tokens_used", 0) +
                validation_result.result.get("tokens_used", 0)
            )
            paper_data["total_tokens_used"] = tokens_used
        
        self.metrics.duration_seconds = timer.duration_seconds
        self.metrics.tokens_used = tokens_used
        self.metrics.items_processed = 1
        
        all_errors = extraction_result.errors + validation_result.errors
        
        output = ModuleOutput(
            task_id=task_id,
            module_id=self.MODULE_ID,
            status=ProcessingStatus.COMPLETED,
            result=paper_data,
            metrics=self.metrics,
            errors=all_errors,
        )
        
        self.logger.end_operation(f"Input processing: {file_path}", success=True)
        return output
    
    def _create_failed_output(self, task_id: str, errors: List[str], timer: Timer) -> ModuleOutput:
        self.metrics.duration_seconds = timer.duration_seconds
        self.metrics.errors_count = len(errors)
        return ModuleOutput(
            task_id=task_id,
            module_id=self.MODULE_ID,
            status=ProcessingStatus.FAILED,
            result={},
            metrics=self.metrics,
            errors=errors,
        )


def create_module(mock_mode: bool = True, **kwargs) -> InputManager:
    return InputManager(mock_mode=mock_mode, **kwargs)
