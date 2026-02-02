"""
LLM Client for BST Multi-Agent System
Module: level3/shared/llm_client.py

Provides a unified interface for Claude API calls with mock mode support.
"""

import os
import json
import time
import re
from dataclasses import dataclass
from typing import Optional, Dict, Any, List
from datetime import datetime

# Try to import anthropic, handle if not installed
try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False


@dataclass
class LLMResponse:
    """Response from LLM"""
    content: str
    tokens_input: int
    tokens_output: int
    model: str
    latency_ms: float
    success: bool
    error: Optional[str] = None
    
    @property
    def total_tokens(self) -> int:
        return self.tokens_input + self.tokens_output


class MockLLMResponses:
    """Mock responses for testing without API calls"""
    
    @staticmethod
    def metadata_extraction(text: str) -> str:
        """Mock metadata extraction response"""
        return json.dumps({
            "title": "Sample Academic Paper: A Comprehensive Analysis",
            "authors": [
                {"name": "Dr. John Smith", "affiliation": "University of Example"},
                {"name": "Jane Doe", "affiliation": "Research Institute"}
            ],
            "abstract": "This paper presents a comprehensive analysis of the subject matter. "
                       "We explore various methodologies and present our findings.",
            "keywords": ["research", "analysis", "methodology", "findings"],
            "publication_date": "2024",
            "venue": "International Journal of Examples"
        })
    
    @staticmethod
    def quality_check(metadata: Dict) -> str:
        """Mock quality check response"""
        return json.dumps({
            "overall_score": 0.85,
            "quality_level": "high",
            "completeness_score": 0.9,
            "accuracy_score": 0.8,
            "issues": ["Minor formatting inconsistencies"],
            "suggestions": ["Consider adding DOI information"],
            "passed": True
        })
    
    @staticmethod
    def citation_analysis(text: str) -> str:
        """Mock citation analysis response"""
        return json.dumps({
            "citations": [
                {
                    "authors": ["Smith, J.", "Doe, J."],
                    "title": "Previous Work on Topic",
                    "year": 2022,
                    "venue": "Journal of Research",
                    "citation_type": "article",
                    "context": "As shown in previous work..."
                },
                {
                    "authors": ["Johnson, A."],
                    "title": "Foundational Methods",
                    "year": 2020,
                    "venue": "Conference on Methods",
                    "citation_type": "conference",
                    "context": "Building on established methods..."
                }
            ],
            "total_citations": 2,
            "citation_patterns": ["Background research", "Methodology"]
        })
    
    @staticmethod
    def topic_extraction(text: str) -> str:
        """Mock topic extraction response"""
        return json.dumps({
            "topics": [
                {
                    "name": "Machine Learning",
                    "keywords": ["neural networks", "deep learning", "AI"],
                    "confidence": 0.9,
                    "description": "Application of ML techniques"
                },
                {
                    "name": "Data Analysis",
                    "keywords": ["statistics", "visualization", "patterns"],
                    "confidence": 0.85,
                    "description": "Statistical analysis methods"
                }
            ],
            "main_theme": "Computational Research Methods",
            "research_areas": ["Computer Science", "Statistics"]
        })
    
    @staticmethod
    def report_generation(paper_data: Dict) -> str:
        """Mock report generation response"""
        title = paper_data.get("title", "Unknown Paper")
        return f"""# Analysis Report: {title}

## Executive Summary
This report provides a comprehensive analysis of the academic paper.

## Key Findings
1. The paper presents novel contributions to the field
2. Methodology is sound and well-documented
3. Results are significant and reproducible

## Metadata Analysis
- Title: {title}
- Quality Score: 85%
- Citations: 2 references identified

## Recommendations
1. Consider expanding the literature review
2. Additional experiments may strengthen conclusions

## Conclusion
Overall, this is a well-structured academic paper with significant contributions.
"""


class LLMClient:
    """
    Client for interacting with Claude API.
    Supports both real API calls and mock mode for testing.
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "claude-sonnet-4-20250514",
        mock_mode: bool = True,
        max_retries: int = 3,
        retry_delay: float = 1.0
    ):
        self.model = model
        self.mock_mode = mock_mode
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        
        # Stats tracking
        self.total_tokens_used = 0
        self.total_api_calls = 0
        self.total_errors = 0
        
        # Initialize client if not in mock mode
        self.client = None
        if not mock_mode:
            api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
            if not api_key:
                raise ValueError("API key required for non-mock mode")
            if not ANTHROPIC_AVAILABLE:
                raise ImportError("anthropic package not installed. Run: pip install anthropic")
            self.client = anthropic.Anthropic(api_key=api_key)
    
    def extract_metadata(self, text: str, max_tokens: int = 2000) -> LLMResponse:
        """Extract metadata from paper text"""
        system_prompt = """You are an expert at extracting metadata from academic papers.
Extract the following information and return it as valid JSON:
- title: The paper's title
- authors: List of authors with name and affiliation if available
- abstract: The paper's abstract
- keywords: List of keywords or key terms
- publication_date: Publication year if found
- venue: Journal or conference name if found

Return ONLY valid JSON, no other text."""

        user_prompt = f"Extract metadata from this academic paper text:\n\n{text[:8000]}"
        
        if self.mock_mode:
            return self._mock_response(MockLLMResponses.metadata_extraction(text))
        
        return self._call_api(system_prompt, user_prompt, max_tokens)
    
    def check_quality(self, metadata: Dict, text: str = "", max_tokens: int = 1500) -> LLMResponse:
        """Check quality of extracted metadata"""
        system_prompt = """You are an expert at evaluating academic paper metadata quality.
Assess the provided metadata and return a JSON quality report with:
- overall_score: 0.0-1.0 overall quality
- quality_level: "high", "medium", "low", or "insufficient"
- completeness_score: 0.0-1.0 how complete the metadata is
- accuracy_score: 0.0-1.0 estimated accuracy
- issues: List of identified issues
- suggestions: List of improvement suggestions
- passed: Boolean whether quality is acceptable

Return ONLY valid JSON."""

        user_prompt = f"Evaluate this metadata quality:\n\n{json.dumps(metadata, indent=2)}"
        
        if self.mock_mode:
            return self._mock_response(MockLLMResponses.quality_check(metadata))
        
        return self._call_api(system_prompt, user_prompt, max_tokens)
    
    def analyze_citations(self, text: str, max_tokens: int = 3000) -> LLMResponse:
        """Extract and analyze citations from paper text"""
        system_prompt = """You are an expert at extracting citations from academic papers.
Find all citations/references and return as JSON:
- citations: List of citations, each with:
  - authors: List of author names
  - title: Work title
  - year: Publication year
  - venue: Journal/conference if found
  - citation_type: "article", "book", "conference", etc.
  - context: Brief context of how it was cited
- total_citations: Count of citations found
- citation_patterns: Common themes in what is cited

Return ONLY valid JSON."""

        user_prompt = f"Extract citations from this text:\n\n{text[:10000]}"
        
        if self.mock_mode:
            return self._mock_response(MockLLMResponses.citation_analysis(text))
        
        return self._call_api(system_prompt, user_prompt, max_tokens)
    
    def extract_topics(self, text: str, max_tokens: int = 2000) -> LLMResponse:
        """Extract main topics from paper text"""
        system_prompt = """You are an expert at identifying research topics in academic papers.
Analyze the text and return as JSON:
- topics: List of topics, each with:
  - name: Topic name
  - keywords: Related keywords
  - confidence: 0.0-1.0 confidence in topic identification
  - description: Brief description
- main_theme: The paper's main theme/contribution
- research_areas: Broader research areas this fits into

Return ONLY valid JSON."""

        user_prompt = f"Extract research topics from this text:\n\n{text[:8000]}"
        
        if self.mock_mode:
            return self._mock_response(MockLLMResponses.topic_extraction(text))
        
        return self._call_api(system_prompt, user_prompt, max_tokens)
    
    def generate_report(self, paper_data: Dict, max_tokens: int = 3000) -> LLMResponse:
        """Generate analysis report for a paper"""
        system_prompt = """You are an expert at writing academic paper analysis reports.
Create a comprehensive but concise report covering:
1. Executive Summary
2. Key Findings
3. Metadata Analysis
4. Citation Overview
5. Topic Analysis
6. Quality Assessment
7. Recommendations

Write in clear, professional language."""

        user_prompt = f"Generate an analysis report for this paper data:\n\n{json.dumps(paper_data, indent=2, default=str)}"
        
        if self.mock_mode:
            return self._mock_response(MockLLMResponses.report_generation(paper_data))
        
        return self._call_api(system_prompt, user_prompt, max_tokens)
    
    def _call_api(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int
    ) -> LLMResponse:
        """Make actual API call to Claude"""
        start_time = time.time()
        
        for attempt in range(self.max_retries):
            try:
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=max_tokens,
                    system=system_prompt,
                    messages=[{"role": "user", "content": user_prompt}]
                )
                
                latency_ms = (time.time() - start_time) * 1000
                
                # Extract response
                content = response.content[0].text if response.content else ""
                tokens_in = response.usage.input_tokens
                tokens_out = response.usage.output_tokens
                
                # Update stats
                self.total_tokens_used += tokens_in + tokens_out
                self.total_api_calls += 1
                
                return LLMResponse(
                    content=content,
                    tokens_input=tokens_in,
                    tokens_output=tokens_out,
                    model=self.model,
                    latency_ms=latency_ms,
                    success=True
                )
                
            except Exception as e:
                self.total_errors += 1
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (attempt + 1))
                else:
                    return LLMResponse(
                        content="",
                        tokens_input=0,
                        tokens_output=0,
                        model=self.model,
                        latency_ms=(time.time() - start_time) * 1000,
                        success=False,
                        error=str(e)
                    )
        
        # Should not reach here
        return LLMResponse(
            content="",
            tokens_input=0,
            tokens_output=0,
            model=self.model,
            latency_ms=0,
            success=False,
            error="Unknown error"
        )
    
    def _mock_response(self, content: str) -> LLMResponse:
        """Generate mock response for testing"""
        self.total_api_calls += 1
        # Simulate some token usage for tracking
        mock_tokens = len(content.split()) * 2
        self.total_tokens_used += mock_tokens
        
        return LLMResponse(
            content=content,
            tokens_input=mock_tokens // 2,
            tokens_output=mock_tokens // 2,
            model=f"{self.model}-mock",
            latency_ms=50.0,  # Simulated latency
            success=True
        )
    
    def parse_json_response(self, response: LLMResponse) -> Dict[str, Any]:
        """Parse JSON from LLM response"""
        if not response.success:
            return {"error": response.error}
        
        try:
            # Try to extract JSON from response
            content = response.content.strip()
            
            # Handle markdown code blocks
            if "```json" in content:
                match = re.search(r'```json\s*(.*?)\s*```', content, re.DOTALL)
                if match:
                    content = match.group(1)
            elif "```" in content:
                match = re.search(r'```\s*(.*?)\s*```', content, re.DOTALL)
                if match:
                    content = match.group(1)
            
            return json.loads(content)
        except json.JSONDecodeError as e:
            return {"error": f"JSON parse error: {str(e)}", "raw_content": response.content}
    
    def get_stats(self) -> Dict[str, Any]:
        """Get client statistics"""
        return {
            "total_tokens_used": self.total_tokens_used,
            "total_api_calls": self.total_api_calls,
            "total_errors": self.total_errors,
            "mock_mode": self.mock_mode,
            "model": self.model
        }


# Convenience function to get a configured client
def get_llm_client(mock_mode: bool = True, **kwargs) -> LLMClient:
    """Get a configured LLM client"""
    return LLMClient(mock_mode=mock_mode, **kwargs)
