"""
M006 - Analysis Coordinator
Level: 2 (Coordinator)
Parent: M003 (Output Manager)
Children: M012 (Citation Analyzer), M013 (Topic Extractor)

Coordinates citation analysis and topic extraction.
"""

import sys
from pathlib import Path
from typing import Optional, Dict, Any, List

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.types import ProcessingStatus, ProcessingMetrics, ModuleOutput
from shared.logger import get_logger
from shared.utils import Timer, generate_id
from level3.M012_citation_analyzer.logic import CitationAnalyzer
from level3.M013_topic_extractor.logic import TopicExtractor


class AnalysisCoordinator:
    MODULE_ID = "M006"
    MODULE_NAME = "Analysis Coordinator"
    
    def __init__(self, mock_mode: bool = True, log_level: str = "INFO"):
        self.logger = get_logger(self.MODULE_ID, level=log_level)
        self.metrics = ProcessingMetrics(module_id=self.MODULE_ID)
        
        self.citation_analyzer = CitationAnalyzer(mock_mode=mock_mode, log_level=log_level)
        self.topic_extractor = TopicExtractor(mock_mode=mock_mode, log_level=log_level)
    
    def process(self, paper_data: Dict[str, Any]) -> ModuleOutput:
        task_id = generate_id("task")
        paper_id = paper_data.get("paper_id", generate_id("paper"))
        text = paper_data.get("raw_text", "")
        self.logger.start_operation(f"Analysis coordination: {paper_id}")
        
        with Timer() as timer:
            # Step 1: Citation analysis
            citation_result = self.citation_analyzer.process(text, paper_id)
            
            # Step 2: Topic extraction
            topic_result = self.topic_extractor.process(text, paper_id)
            
            # Combine results
            combined_result = {
                "paper_id": paper_id,
                "citations": citation_result.result.get("citations", []),
                "citation_count": citation_result.result.get("citation_count", 0),
                "citation_patterns": citation_result.result.get("patterns", []),
                "topics": topic_result.result.get("topics", []),
                "topic_count": topic_result.result.get("topic_count", 0),
                "main_theme": topic_result.result.get("main_theme", ""),
                "research_areas": topic_result.result.get("research_areas", []),
                "tokens_used": (
                    citation_result.result.get("tokens_used", 0) +
                    topic_result.result.get("tokens_used", 0)
                ),
            }
        
        self.metrics.duration_seconds = timer.duration_seconds
        self.metrics.tokens_used = combined_result.get("tokens_used", 0)
        self.metrics.items_processed = 1
        
        all_errors = citation_result.errors + topic_result.errors
        
        output = ModuleOutput(
            task_id=task_id,
            module_id=self.MODULE_ID,
            status=ProcessingStatus.COMPLETED,
            result=combined_result,
            metrics=self.metrics,
            errors=all_errors,
        )
        
        self.logger.end_operation(f"Analysis coordination: {paper_id}", success=True)
        return output


def create_module(mock_mode: bool = True, **kwargs) -> AnalysisCoordinator:
    return AnalysisCoordinator(mock_mode=mock_mode, **kwargs)
