"""
M004 - Extraction Coordinator
Level: 2 (Coordinator)
Parent: M002 (Input Manager)
Children: M008 (PDF Reader), M009 (Metadata Extractor)

Coordinates PDF reading and metadata extraction.
"""

import sys
from pathlib import Path
from typing import Optional, Dict, Any, List

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.types import ProcessingStatus, ProcessingMetrics, ModuleOutput
from shared.logger import get_logger
from shared.utils import Timer, generate_id
from level3.M008_pdf_reader.logic import PDFReader
from level3.M009_metadata_extractor.logic import MetadataExtractor


class ExtractionCoordinator:
    MODULE_ID = "M004"
    MODULE_NAME = "Extraction Coordinator"
    
    def __init__(self, mock_mode: bool = True, log_level: str = "INFO"):
        self.logger = get_logger(self.MODULE_ID, level=log_level)
        self.metrics = ProcessingMetrics(module_id=self.MODULE_ID)
        
        # Initialize children
        self.pdf_reader = PDFReader(log_level=log_level)
        self.metadata_extractor = MetadataExtractor(mock_mode=mock_mode, log_level=log_level)
    
    def process(self, file_path: str) -> ModuleOutput:
        task_id = generate_id("task")
        self.logger.start_operation(f"Extraction coordination: {file_path}")
        
        with Timer() as timer:
            # Step 1: Read PDF
            pdf_result = self.pdf_reader.process(file_path)
            
            if pdf_result.status != ProcessingStatus.COMPLETED:
                return self._create_output(task_id, False, pdf_result.errors, timer)
            
            text = pdf_result.result.get("text", "")
            paper_id = generate_id("paper")
            
            # Step 2: Extract metadata
            metadata_result = self.metadata_extractor.process(text, paper_id)
            
            # Combine results
            combined_result = {
                "paper_id": paper_id,
                "file_path": file_path,
                "raw_text": text,
                "page_count": pdf_result.result.get("page_count", 0),
                "word_count": pdf_result.result.get("word_count", 0),
                "file_hash": pdf_result.result.get("file_hash", ""),
                "metadata": metadata_result.result.get("metadata"),
                "tokens_used": metadata_result.result.get("tokens_used", 0),
            }
        
        self.metrics.duration_seconds = timer.duration_seconds
        self.metrics.tokens_used = combined_result.get("tokens_used", 0)
        self.metrics.items_processed = 1
        
        output = ModuleOutput(
            task_id=task_id,
            module_id=self.MODULE_ID,
            status=ProcessingStatus.COMPLETED,
            result=combined_result,
            metrics=self.metrics,
            errors=metadata_result.errors,
        )
        
        self.logger.end_operation(f"Extraction coordination: {file_path}", success=True)
        return output
    
    def _create_output(self, task_id: str, success: bool, errors: List[str], timer: Timer) -> ModuleOutput:
        self.metrics.duration_seconds = timer.duration_seconds
        return ModuleOutput(
            task_id=task_id,
            module_id=self.MODULE_ID,
            status=ProcessingStatus.COMPLETED if success else ProcessingStatus.FAILED,
            result={},
            metrics=self.metrics,
            errors=errors,
        )


def create_module(mock_mode: bool = True, **kwargs) -> ExtractionCoordinator:
    return ExtractionCoordinator(mock_mode=mock_mode, **kwargs)
