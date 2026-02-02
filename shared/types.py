"""
Shared Type Definitions for BST Multi-Agent System
Module: shared/types.py
"""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime
import uuid


class ProcessingStatus(Enum):
    """Status of processing tasks"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class QualityLevel(Enum):
    """Quality assessment levels"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INSUFFICIENT = "insufficient"


class ModuleType(Enum):
    """Types of modules in the BST"""
    ROOT = "root"
    MANAGER = "manager"
    COORDINATOR = "coordinator"
    WORKER = "worker"


@dataclass
class Author:
    """Author information"""
    name: str
    email: Optional[str] = None
    affiliation: Optional[str] = None
    orcid: Optional[str] = None


@dataclass
class Citation:
    """Citation/reference information"""
    citation_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    authors: List[str] = field(default_factory=list)
    title: str = ""
    year: Optional[int] = None
    venue: Optional[str] = None
    doi: Optional[str] = None
    citation_type: str = "unknown"  # article, book, conference, etc.
    raw_text: str = ""
    context: str = ""  # Where this citation was mentioned


@dataclass
class Topic:
    """Extracted topic information"""
    topic_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    name: str = ""
    keywords: List[str] = field(default_factory=list)
    confidence: float = 0.0
    description: str = ""
    relevance_score: float = 0.0


@dataclass
class PaperMetadata:
    """Extracted paper metadata"""
    paper_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    title: str = ""
    authors: List[Author] = field(default_factory=list)
    abstract: str = ""
    keywords: List[str] = field(default_factory=list)
    publication_date: Optional[str] = None
    venue: Optional[str] = None
    doi: Optional[str] = None
    page_count: int = 0
    word_count: int = 0


@dataclass
class QualityReport:
    """Quality assessment report"""
    overall_score: float = 0.0
    quality_level: QualityLevel = QualityLevel.INSUFFICIENT
    completeness_score: float = 0.0
    accuracy_score: float = 0.0
    issues: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)
    passed: bool = False


@dataclass
class ValidationResult:
    """Format validation result"""
    is_valid: bool = False
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    field_status: Dict[str, bool] = field(default_factory=dict)


@dataclass
class ProcessingMetrics:
    """Metrics for processing operations"""
    module_id: str = ""
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    duration_seconds: float = 0.0
    tokens_used: int = 0
    api_calls: int = 0
    errors_count: int = 0
    items_processed: int = 0


@dataclass
class ModuleInput:
    """Standard input for all modules"""
    task_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    source_module: str = ""
    target_module: str = ""
    payload: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ModuleOutput:
    """Standard output for all modules"""
    task_id: str = ""
    module_id: str = ""
    status: ProcessingStatus = ProcessingStatus.PENDING
    result: Dict[str, Any] = field(default_factory=dict)
    metrics: ProcessingMetrics = field(default_factory=ProcessingMetrics)
    errors: List[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class PaperData:
    """Complete paper data structure"""
    paper_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    file_path: str = ""
    raw_text: str = ""
    metadata: Optional[PaperMetadata] = None
    citations: List[Citation] = field(default_factory=list)
    topics: List[Topic] = field(default_factory=list)
    quality_report: Optional[QualityReport] = None
    validation_result: Optional[ValidationResult] = None
    processing_status: ProcessingStatus = ProcessingStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)


@dataclass
class BatchResult:
    """Result of batch processing"""
    batch_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    papers: List[PaperData] = field(default_factory=list)
    total_count: int = 0
    success_count: int = 0
    failed_count: int = 0
    skipped_count: int = 0
    total_tokens_used: int = 0
    total_duration_seconds: float = 0.0
    errors: List[str] = field(default_factory=list)


def paper_data_to_dict(paper: PaperData) -> Dict[str, Any]:
    """Convert PaperData to dictionary for serialization"""
    return {
        "paper_id": paper.paper_id,
        "file_path": paper.file_path,
        "raw_text": paper.raw_text[:500] + "..." if len(paper.raw_text) > 500 else paper.raw_text,
        "metadata": {
            "title": paper.metadata.title if paper.metadata else "",
            "authors": [{"name": a.name, "affiliation": a.affiliation} 
                       for a in (paper.metadata.authors if paper.metadata else [])],
            "abstract": paper.metadata.abstract if paper.metadata else "",
            "keywords": paper.metadata.keywords if paper.metadata else [],
        } if paper.metadata else None,
        "citations_count": len(paper.citations),
        "topics_count": len(paper.topics),
        "quality_score": paper.quality_report.overall_score if paper.quality_report else 0,
        "is_valid": paper.validation_result.is_valid if paper.validation_result else False,
        "status": paper.processing_status.value,
    }
