"""
M009 - Metadata Extractor Module
Level: 3 (Worker/Leaf)
Parent: M004 (Extraction Coordinator)

Extracts structured metadata from paper text using LLM.
Uses Claude API for intelligent extraction.
"""

import sys
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from datetime import datetime

# Add parent paths for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.types import (
    ProcessingStatus, ProcessingMetrics, ModuleOutput,
    PaperMetadata, Author
)
from shared.logger import get_logger
from shared.utils import Timer, generate_id, safe_get
from level3.shared.llm_client import LLMClient, get_llm_client


@dataclass
class MetadataExtractionResult:
    """Result of metadata extraction"""
    success: bool
    metadata: Optional[PaperMetadata] = None
    raw_response: str = ""
    tokens_used: int = 0
    errors: List[str] = field(default_factory=list)


class MetadataExtractor:
    """
    Metadata Extractor Module (M009)
    
    Uses LLM to extract structured metadata from academic paper text.
    Extracts: title, authors, abstract, keywords, publication info.
    """
    
    MODULE_ID = "M009"
    MODULE_NAME = "Metadata Extractor"
    TOKEN_BUDGET = 13750
    
    def __init__(
        self,
        mock_mode: bool = True,
        api_key: Optional[str] = None,
        log_level: str = "INFO"
    ):
        self.logger = get_logger(self.MODULE_ID, level=log_level)
        self.llm_client = get_llm_client(mock_mode=mock_mode, api_key=api_key)
        self.metrics = ProcessingMetrics(module_id=self.MODULE_ID)
        self.tokens_used = 0
    
    def process(self, text: str, paper_id: Optional[str] = None) -> ModuleOutput:
        """
        Main processing entry point.
        
        Args:
            text: Raw paper text
            paper_id: Optional paper identifier
            
        Returns:
            ModuleOutput with extracted metadata
        """
        task_id = generate_id("task")
        paper_id = paper_id or generate_id("paper")
        self.logger.start_operation(f"Extracting metadata for paper: {paper_id}")
        
        with Timer() as timer:
            result = self.extract_metadata(text, paper_id)
        
        # Update metrics
        self.metrics.duration_seconds = timer.duration_seconds
        self.metrics.tokens_used = result.tokens_used
        self.metrics.api_calls = 1 if result.success else 0
        self.metrics.items_processed = 1 if result.success else 0
        self.metrics.errors_count = len(result.errors)
        
        # Create output
        output = ModuleOutput(
            task_id=task_id,
            module_id=self.MODULE_ID,
            status=ProcessingStatus.COMPLETED if result.success else ProcessingStatus.FAILED,
            result={
                "paper_id": paper_id,
                "metadata": self._metadata_to_dict(result.metadata) if result.metadata else None,
                "tokens_used": result.tokens_used,
            },
            metrics=self.metrics,
            errors=result.errors,
        )
        
        self.logger.end_operation(f"Extracting metadata for paper: {paper_id}", success=result.success)
        self.logger.log_tokens(result.tokens_used, "metadata_extraction")
        
        return output
    
    def extract_metadata(self, text: str, paper_id: str) -> MetadataExtractionResult:
        """
        Extract metadata from text using LLM.
        
        Args:
            text: Raw paper text
            paper_id: Paper identifier
            
        Returns:
            MetadataExtractionResult with extracted data
        """
        if not text or len(text.strip()) < 100:
            return MetadataExtractionResult(
                success=False,
                errors=["Text too short for metadata extraction (min 100 chars)"]
            )
        
        # Check token budget
        if self.tokens_used >= self.TOKEN_BUDGET:
            return MetadataExtractionResult(
                success=False,
                errors=[f"Token budget exhausted ({self.tokens_used}/{self.TOKEN_BUDGET})"]
            )
        
        # Call LLM
        try:
            response = self.llm_client.extract_metadata(text)
            
            if not response.success:
                return MetadataExtractionResult(
                    success=False,
                    errors=[response.error or "LLM call failed"],
                    tokens_used=response.total_tokens
                )
            
            # Update token tracking
            self.tokens_used += response.total_tokens
            
            # Parse response
            parsed = self.llm_client.parse_json_response(response)
            
            if "error" in parsed:
                return MetadataExtractionResult(
                    success=False,
                    raw_response=response.content,
                    tokens_used=response.total_tokens,
                    errors=[parsed["error"]]
                )
            
            # Build metadata object
            metadata = self._build_metadata(parsed, paper_id, len(text.split()))
            
            return MetadataExtractionResult(
                success=True,
                metadata=metadata,
                raw_response=response.content,
                tokens_used=response.total_tokens
            )
            
        except Exception as e:
            self.logger.exception(f"Metadata extraction error: {e}")
            return MetadataExtractionResult(
                success=False,
                errors=[f"Extraction error: {str(e)}"]
            )
    
    def _build_metadata(self, parsed: Dict, paper_id: str, word_count: int) -> PaperMetadata:
        """Build PaperMetadata from parsed response"""
        # Extract authors
        authors = []
        for author_data in parsed.get("authors", []):
            if isinstance(author_data, dict):
                authors.append(Author(
                    name=author_data.get("name", "Unknown"),
                    email=author_data.get("email"),
                    affiliation=author_data.get("affiliation"),
                    orcid=author_data.get("orcid")
                ))
            elif isinstance(author_data, str):
                authors.append(Author(name=author_data))
        
        # Extract keywords
        keywords = parsed.get("keywords", [])
        if isinstance(keywords, str):
            keywords = [k.strip() for k in keywords.split(",")]
        
        return PaperMetadata(
            paper_id=paper_id,
            title=parsed.get("title", ""),
            authors=authors,
            abstract=parsed.get("abstract", ""),
            keywords=keywords,
            publication_date=parsed.get("publication_date"),
            venue=parsed.get("venue"),
            doi=parsed.get("doi"),
            word_count=word_count
        )
    
    def _metadata_to_dict(self, metadata: PaperMetadata) -> Dict[str, Any]:
        """Convert metadata to dictionary"""
        return {
            "paper_id": metadata.paper_id,
            "title": metadata.title,
            "authors": [
                {
                    "name": a.name,
                    "email": a.email,
                    "affiliation": a.affiliation,
                    "orcid": a.orcid
                }
                for a in metadata.authors
            ],
            "abstract": metadata.abstract,
            "keywords": metadata.keywords,
            "publication_date": metadata.publication_date,
            "venue": metadata.venue,
            "doi": metadata.doi,
            "word_count": metadata.word_count
        }
    
    def get_metrics(self) -> ProcessingMetrics:
        """Get current metrics"""
        return self.metrics
    
    def get_token_usage(self) -> Dict[str, int]:
        """Get token usage statistics"""
        return {
            "used": self.tokens_used,
            "budget": self.TOKEN_BUDGET,
            "remaining": max(0, self.TOKEN_BUDGET - self.tokens_used)
        }


def create_module(mock_mode: bool = True, **kwargs) -> MetadataExtractor:
    """Factory function to create module instance"""
    return MetadataExtractor(mock_mode=mock_mode, **kwargs)


if __name__ == "__main__":
    # Test with sample text
    sample_text = """
    Machine Learning for Climate Prediction: A Comprehensive Review
    
    John Smith¹, Jane Doe²
    ¹University of Example, ²Research Institute
    
    Abstract
    This paper presents a comprehensive review of machine learning techniques
    applied to climate prediction. We survey recent advances in deep learning,
    ensemble methods, and hybrid approaches. Our analysis covers both short-term
    weather forecasting and long-term climate projections.
    
    Keywords: machine learning, climate prediction, deep learning, forecasting
    
    1. Introduction
    Climate prediction remains one of the most important challenges...
    """
    
    extractor = create_module(mock_mode=True)
    result = extractor.process(sample_text)
    
    print(f"Status: {result.status.value}")
    print(f"Tokens used: {result.result.get('tokens_used', 0)}")
    if result.result.get("metadata"):
        print(f"Title: {result.result['metadata'].get('title', 'N/A')}")
        print(f"Authors: {len(result.result['metadata'].get('authors', []))}")
