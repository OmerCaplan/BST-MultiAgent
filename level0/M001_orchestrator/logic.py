"""
M001 - Orchestrator (Root)
Level: 0 (Root)
Children: M002 (Input Manager), M003 (Output Manager)

Main entry point for the BST Multi-Agent System.
Orchestrates the complete paper analysis pipeline.
"""

import sys
import os
from pathlib import Path
from typing import Optional, Dict, Any, List
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.types import ProcessingStatus, ProcessingMetrics, ModuleOutput, BatchResult
from shared.logger import get_logger
from shared.utils import Timer, generate_id, batch_items, format_duration
from shared.config import get_config
from level1.M002_input_manager.logic import InputManager
from level1.M003_output_manager.logic import OutputManager


class Orchestrator:
    """
    Root Orchestrator (M001)
    
    The supreme coordinator of the BST Multi-Agent System.
    Manages the complete paper analysis pipeline from PDF to report.
    """
    
    MODULE_ID = "M001"
    MODULE_NAME = "Orchestrator"
    
    def __init__(
        self,
        mock_mode: bool = True,
        db_path: str = "paper_analysis.db",
        log_level: str = "INFO"
    ):
        self.logger = get_logger(self.MODULE_ID, level=log_level)
        self.metrics = ProcessingMetrics(module_id=self.MODULE_ID)
        self.config = get_config()
        
        # Initialize managers
        self.input_manager = InputManager(mock_mode=mock_mode, log_level=log_level)
        self.output_manager = OutputManager(mock_mode=mock_mode, db_path=db_path, log_level=log_level)
        
        # Tracking
        self.total_tokens_used = 0
        self.papers_processed = 0
    
    def process_paper(self, file_path: str) -> ModuleOutput:
        """
        Process a single paper through the complete pipeline.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            ModuleOutput with complete analysis results
        """
        task_id = generate_id("task")
        self.logger.start_operation(f"Processing paper: {file_path}")
        
        with Timer() as timer:
            # Phase 1: Input processing (extraction + validation)
            input_result = self.input_manager.process(file_path)
            
            if input_result.status != ProcessingStatus.COMPLETED:
                return self._create_failed_output(task_id, input_result.errors, timer)
            
            paper_data = input_result.result
            
            # Phase 2: Output processing (analysis + storage)
            output_result = self.output_manager.process(paper_data)
            
            final_result = output_result.result
            final_result["processing_time_seconds"] = timer.duration_seconds
        
        self.metrics.duration_seconds = timer.duration_seconds
        self.metrics.tokens_used = final_result.get("total_tokens_used", 0)
        self.metrics.items_processed = 1
        
        self.total_tokens_used += self.metrics.tokens_used
        self.papers_processed += 1
        
        all_errors = input_result.errors + output_result.errors
        success = output_result.status == ProcessingStatus.COMPLETED
        
        output = ModuleOutput(
            task_id=task_id,
            module_id=self.MODULE_ID,
            status=ProcessingStatus.COMPLETED if success else ProcessingStatus.FAILED,
            result=final_result,
            metrics=self.metrics,
            errors=all_errors,
        )
        
        self.logger.end_operation(f"Processing paper: {file_path}", success=success)
        self.logger.log_metrics(
            tokens=self.metrics.tokens_used,
            duration=format_duration(timer.duration_seconds)
        )
        
        return output
    
    def process_batch(self, file_paths: List[str]) -> BatchResult:
        """
        Process multiple papers in batch.
        
        Args:
            file_paths: List of PDF file paths
            
        Returns:
            BatchResult with aggregated results
        """
        batch_id = generate_id("batch")
        self.logger.start_operation(f"Batch processing: {len(file_paths)} papers")
        
        results = []
        success_count = 0
        failed_count = 0
        total_tokens = 0
        errors = []
        
        start_time = datetime.now()
        
        for i, file_path in enumerate(file_paths):
            self.logger.info(f"Processing {i+1}/{len(file_paths)}: {file_path}")
            
            try:
                result = self.process_paper(file_path)
                
                if result.status == ProcessingStatus.COMPLETED:
                    success_count += 1
                else:
                    failed_count += 1
                    errors.extend(result.errors)
                
                total_tokens += result.metrics.tokens_used
                results.append(result)
                
            except Exception as e:
                failed_count += 1
                errors.append(f"Error processing {file_path}: {str(e)}")
                self.logger.exception(f"Error processing {file_path}")
        
        end_time = datetime.now()
        total_duration = (end_time - start_time).total_seconds()
        
        batch_result = BatchResult(
            batch_id=batch_id,
            total_count=len(file_paths),
            success_count=success_count,
            failed_count=failed_count,
            skipped_count=0,
            total_tokens_used=total_tokens,
            total_duration_seconds=total_duration,
            errors=errors
        )
        
        self.logger.end_operation(f"Batch processing: {len(file_paths)} papers", success=failed_count == 0)
        self.logger.log_metrics(
            total=len(file_paths),
            success=success_count,
            failed=failed_count,
            tokens=total_tokens,
            duration=format_duration(total_duration)
        )
        
        return batch_result
    
    def process_directory(self, directory_path: str, pattern: str = "*.pdf") -> BatchResult:
        """
        Process all PDF files in a directory.
        
        Args:
            directory_path: Path to directory
            pattern: File pattern to match
            
        Returns:
            BatchResult with aggregated results
        """
        path = Path(directory_path)
        if not path.exists() or not path.is_dir():
            return BatchResult(
                batch_id=generate_id("batch"),
                errors=[f"Invalid directory: {directory_path}"]
            )
        
        file_paths = [str(f) for f in path.glob(pattern)]
        
        if not file_paths:
            return BatchResult(
                batch_id=generate_id("batch"),
                errors=[f"No files matching {pattern} in {directory_path}"]
            )
        
        return self.process_batch(file_paths)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get overall statistics"""
        return {
            "papers_processed": self.papers_processed,
            "total_tokens_used": self.total_tokens_used,
            "token_budget": self.config.token_budget.total_budget,
            "tokens_remaining": self.config.token_budget.total_budget - self.total_tokens_used,
        }
    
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


def create_module(mock_mode: bool = True, db_path: str = "paper_analysis.db", **kwargs) -> Orchestrator:
    """Factory function to create orchestrator instance"""
    return Orchestrator(mock_mode=mock_mode, db_path=db_path, **kwargs)


# CLI entry point
if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="BST Multi-Agent Paper Analysis System")
    parser.add_argument("input", help="PDF file or directory to process")
    parser.add_argument("--mock", action="store_true", help="Use mock LLM mode")
    parser.add_argument("--db", default="paper_analysis.db", help="Database path")
    
    args = parser.parse_args()
    
    orchestrator = create_module(mock_mode=args.mock, db_path=args.db)
    
    if os.path.isfile(args.input):
        result = orchestrator.process_paper(args.input)
        print(f"\nStatus: {result.status.value}")
        print(f"Tokens used: {result.metrics.tokens_used}")
    elif os.path.isdir(args.input):
        result = orchestrator.process_directory(args.input)
        print(f"\nBatch complete: {result.success_count}/{result.total_count} successful")
        print(f"Total tokens: {result.total_tokens_used}")
    else:
        print(f"Error: {args.input} not found")
