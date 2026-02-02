"""
M005 - Validation Coordinator
Level: 2 (Coordinator)
Parent: M002 (Input Manager)
Children: M010 (Quality Checker), M011 (Format Validator)

Coordinates quality checking and format validation.
"""

import sys
from pathlib import Path
from typing import Optional, Dict, Any, List

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.types import ProcessingStatus, ProcessingMetrics, ModuleOutput
from shared.logger import get_logger
from shared.utils import Timer, generate_id
from level3.M010_quality_checker.logic import QualityChecker
from level3.M011_format_validator.logic import FormatValidator


class ValidationCoordinator:
    MODULE_ID = "M005"
    MODULE_NAME = "Validation Coordinator"
    
    def __init__(self, mock_mode: bool = True, log_level: str = "INFO"):
        self.logger = get_logger(self.MODULE_ID, level=log_level)
        self.metrics = ProcessingMetrics(module_id=self.MODULE_ID)
        
        self.quality_checker = QualityChecker(mock_mode=mock_mode, log_level=log_level)
        self.format_validator = FormatValidator(log_level=log_level)
    
    def process(self, paper_data: Dict[str, Any]) -> ModuleOutput:
        task_id = generate_id("task")
        paper_id = paper_data.get("paper_id", generate_id("paper"))
        self.logger.start_operation(f"Validation coordination: {paper_id}")
        
        metadata = paper_data.get("metadata", {})
        text = paper_data.get("raw_text", "")
        
        with Timer() as timer:
            # Step 1: Format validation
            format_result = self.format_validator.process(metadata)
            
            # Step 2: Quality check
            quality_result = self.quality_checker.process(metadata, text)
            
            # Combine results
            combined_result = {
                "paper_id": paper_id,
                "validation_result": format_result.result.get("validation_result"),
                "is_valid": format_result.result.get("is_valid", False),
                "quality_report": quality_result.result.get("quality_report"),
                "tokens_used": quality_result.result.get("tokens_used", 0),
            }
        
        self.metrics.duration_seconds = timer.duration_seconds
        self.metrics.tokens_used = combined_result.get("tokens_used", 0)
        self.metrics.items_processed = 1
        
        all_errors = format_result.errors + quality_result.errors
        
        output = ModuleOutput(
            task_id=task_id,
            module_id=self.MODULE_ID,
            status=ProcessingStatus.COMPLETED,
            result=combined_result,
            metrics=self.metrics,
            errors=all_errors,
        )
        
        self.logger.end_operation(f"Validation coordination: {paper_id}", success=True)
        return output


def create_module(mock_mode: bool = True, **kwargs) -> ValidationCoordinator:
    return ValidationCoordinator(mock_mode=mock_mode, **kwargs)
