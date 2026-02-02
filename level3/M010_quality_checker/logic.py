"""
M010 - Quality Checker Module
Level: 3 (Worker/Leaf)
Parent: M005 (Validation Coordinator)

Validates extraction quality using LLM assessment.
"""

import sys
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.types import (
    ProcessingStatus, ProcessingMetrics, ModuleOutput,
    QualityReport, QualityLevel
)
from shared.logger import get_logger
from shared.utils import Timer, generate_id
from level3.shared.llm_client import get_llm_client


@dataclass
class QualityCheckResult:
    success: bool
    report: Optional[QualityReport] = None
    tokens_used: int = 0
    errors: List[str] = field(default_factory=list)


class QualityChecker:
    MODULE_ID = "M010"
    MODULE_NAME = "Quality Checker"
    TOKEN_BUDGET = 13750
    
    def __init__(self, mock_mode: bool = True, api_key: Optional[str] = None, log_level: str = "INFO"):
        self.logger = get_logger(self.MODULE_ID, level=log_level)
        self.llm_client = get_llm_client(mock_mode=mock_mode, api_key=api_key)
        self.metrics = ProcessingMetrics(module_id=self.MODULE_ID)
        self.tokens_used = 0
    
    def process(self, metadata: Dict[str, Any], text: str = "") -> ModuleOutput:
        task_id = generate_id("task")
        paper_id = metadata.get("paper_id", generate_id("paper"))
        self.logger.start_operation(f"Quality check: {paper_id}")
        
        with Timer() as timer:
            result = self.check_quality(metadata, text)
        
        self.metrics.duration_seconds = timer.duration_seconds
        self.metrics.tokens_used = result.tokens_used
        self.metrics.items_processed = 1 if result.success else 0
        
        output = ModuleOutput(
            task_id=task_id,
            module_id=self.MODULE_ID,
            status=ProcessingStatus.COMPLETED if result.success else ProcessingStatus.FAILED,
            result={
                "paper_id": paper_id,
                "quality_report": self._report_to_dict(result.report) if result.report else None,
            },
            metrics=self.metrics,
            errors=result.errors,
        )
        
        self.logger.end_operation(f"Quality check: {paper_id}", success=result.success)
        return output
    
    def check_quality(self, metadata: Dict[str, Any], text: str = "") -> QualityCheckResult:
        if not metadata:
            return QualityCheckResult(success=False, errors=["No metadata provided"])
        
        basic_result = self._basic_quality_check(metadata)
        
        try:
            response = self.llm_client.check_quality(metadata, text)
            if not response.success:
                return QualityCheckResult(success=True, report=basic_result)
            
            self.tokens_used += response.total_tokens
            parsed = self.llm_client.parse_json_response(response)
            
            if "error" in parsed:
                return QualityCheckResult(success=True, report=basic_result, tokens_used=response.total_tokens)
            
            report = self._build_report(parsed)
            return QualityCheckResult(success=True, report=report, tokens_used=response.total_tokens)
        except Exception as e:
            return QualityCheckResult(success=True, report=basic_result, errors=[str(e)])
    
    def _basic_quality_check(self, metadata: Dict[str, Any]) -> QualityReport:
        issues = []
        score = 0.0
        
        if metadata.get("title"):
            score += 0.3
        else:
            issues.append("Missing title")
        
        authors = metadata.get("authors", [])
        if authors and len(authors) > 0:
            score += 0.3
        else:
            issues.append("Missing authors")
        
        if metadata.get("abstract") and len(metadata.get("abstract", "")) > 50:
            score += 0.3
        else:
            issues.append("Missing or short abstract")
        
        if metadata.get("keywords"):
            score += 0.1
        
        level = QualityLevel.HIGH if score >= 0.8 else QualityLevel.MEDIUM if score >= 0.5 else QualityLevel.LOW
        
        return QualityReport(
            overall_score=score,
            quality_level=level,
            completeness_score=score,
            accuracy_score=score,
            issues=issues,
            suggestions=["Review flagged issues"],
            passed=score >= 0.5
        )
    
    def _build_report(self, parsed: Dict) -> QualityReport:
        level_str = parsed.get("quality_level", "medium").lower()
        level_map = {"high": QualityLevel.HIGH, "medium": QualityLevel.MEDIUM, 
                     "low": QualityLevel.LOW, "insufficient": QualityLevel.INSUFFICIENT}
        
        return QualityReport(
            overall_score=float(parsed.get("overall_score", 0.0)),
            quality_level=level_map.get(level_str, QualityLevel.MEDIUM),
            completeness_score=float(parsed.get("completeness_score", 0.0)),
            accuracy_score=float(parsed.get("accuracy_score", 0.0)),
            issues=parsed.get("issues", []),
            suggestions=parsed.get("suggestions", []),
            passed=parsed.get("passed", False)
        )
    
    def _report_to_dict(self, report: QualityReport) -> Dict:
        return {
            "overall_score": report.overall_score,
            "quality_level": report.quality_level.value,
            "completeness_score": report.completeness_score,
            "accuracy_score": report.accuracy_score,
            "issues": report.issues,
            "suggestions": report.suggestions,
            "passed": report.passed
        }


def create_module(mock_mode: bool = True, **kwargs) -> QualityChecker:
    return QualityChecker(mock_mode=mock_mode, **kwargs)
