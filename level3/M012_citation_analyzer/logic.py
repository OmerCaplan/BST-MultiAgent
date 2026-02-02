"""
M012 - Citation Analyzer Module
Level: 3 (Worker/Leaf)
Parent: M006 (Analysis Coordinator)

Extracts and analyzes citations using LLM.
"""

import sys
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.types import ProcessingStatus, ProcessingMetrics, ModuleOutput, Citation
from shared.logger import get_logger
from shared.utils import Timer, generate_id, extract_year_from_text
from level3.shared.llm_client import get_llm_client


@dataclass
class CitationAnalysisResult:
    success: bool
    citations: List[Citation] = field(default_factory=list)
    patterns: List[str] = field(default_factory=list)
    tokens_used: int = 0
    errors: List[str] = field(default_factory=list)


class CitationAnalyzer:
    MODULE_ID = "M012"
    MODULE_NAME = "Citation Analyzer"
    TOKEN_BUDGET = 13750
    
    def __init__(self, mock_mode: bool = True, api_key: Optional[str] = None, log_level: str = "INFO"):
        self.logger = get_logger(self.MODULE_ID, level=log_level)
        self.llm_client = get_llm_client(mock_mode=mock_mode, api_key=api_key)
        self.metrics = ProcessingMetrics(module_id=self.MODULE_ID)
        self.tokens_used = 0
    
    def process(self, text: str, paper_id: Optional[str] = None) -> ModuleOutput:
        task_id = generate_id("task")
        paper_id = paper_id or generate_id("paper")
        self.logger.start_operation(f"Citation analysis: {paper_id}")
        
        with Timer() as timer:
            result = self.analyze_citations(text, paper_id)
        
        self.metrics.duration_seconds = timer.duration_seconds
        self.metrics.tokens_used = result.tokens_used
        self.metrics.items_processed = len(result.citations)
        
        output = ModuleOutput(
            task_id=task_id,
            module_id=self.MODULE_ID,
            status=ProcessingStatus.COMPLETED if result.success else ProcessingStatus.FAILED,
            result={
                "paper_id": paper_id,
                "citations": [self._citation_to_dict(c) for c in result.citations],
                "citation_count": len(result.citations),
                "patterns": result.patterns,
            },
            metrics=self.metrics,
            errors=result.errors,
        )
        
        self.logger.end_operation(f"Citation analysis: {paper_id}", success=result.success)
        self.logger.log_metrics(citations_found=len(result.citations))
        return output
    
    def analyze_citations(self, text: str, paper_id: str) -> CitationAnalysisResult:
        if not text or len(text) < 100:
            return CitationAnalysisResult(success=False, errors=["Text too short"])
        
        try:
            response = self.llm_client.analyze_citations(text)
            if not response.success:
                return CitationAnalysisResult(success=False, errors=[response.error or "LLM failed"])
            
            self.tokens_used += response.total_tokens
            parsed = self.llm_client.parse_json_response(response)
            
            if "error" in parsed:
                return CitationAnalysisResult(success=False, errors=[parsed["error"]], tokens_used=response.total_tokens)
            
            citations = self._build_citations(parsed.get("citations", []))
            patterns = parsed.get("citation_patterns", [])
            
            return CitationAnalysisResult(
                success=True,
                citations=citations,
                patterns=patterns,
                tokens_used=response.total_tokens
            )
        except Exception as e:
            return CitationAnalysisResult(success=False, errors=[str(e)])
    
    def _build_citations(self, citations_data: List[Dict]) -> List[Citation]:
        citations = []
        for data in citations_data:
            citation = Citation(
                citation_id=generate_id("cite"),
                authors=data.get("authors", []),
                title=data.get("title", ""),
                year=data.get("year"),
                venue=data.get("venue"),
                doi=data.get("doi"),
                citation_type=data.get("citation_type", "unknown"),
                raw_text=data.get("raw_text", ""),
                context=data.get("context", "")
            )
            citations.append(citation)
        return citations
    
    def _citation_to_dict(self, citation: Citation) -> Dict:
        return {
            "citation_id": citation.citation_id,
            "authors": citation.authors,
            "title": citation.title,
            "year": citation.year,
            "venue": citation.venue,
            "doi": citation.doi,
            "citation_type": citation.citation_type,
            "context": citation.context
        }


def create_module(mock_mode: bool = True, **kwargs) -> CitationAnalyzer:
    return CitationAnalyzer(mock_mode=mock_mode, **kwargs)
