"""
M013 - Topic Extractor Module
Level: 3 (Worker/Leaf)
Parent: M006 (Analysis Coordinator)

Extracts research topics using LLM.
"""

import sys
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.types import ProcessingStatus, ProcessingMetrics, ModuleOutput, Topic
from shared.logger import get_logger
from shared.utils import Timer, generate_id
from level3.shared.llm_client import get_llm_client


@dataclass
class TopicExtractionResult:
    success: bool
    topics: List[Topic] = field(default_factory=list)
    main_theme: str = ""
    research_areas: List[str] = field(default_factory=list)
    tokens_used: int = 0
    errors: List[str] = field(default_factory=list)


class TopicExtractor:
    MODULE_ID = "M013"
    MODULE_NAME = "Topic Extractor"
    TOKEN_BUDGET = 13750
    
    def __init__(self, mock_mode: bool = True, api_key: Optional[str] = None, log_level: str = "INFO"):
        self.logger = get_logger(self.MODULE_ID, level=log_level)
        self.llm_client = get_llm_client(mock_mode=mock_mode, api_key=api_key)
        self.metrics = ProcessingMetrics(module_id=self.MODULE_ID)
        self.tokens_used = 0
    
    def process(self, text: str, paper_id: Optional[str] = None) -> ModuleOutput:
        task_id = generate_id("task")
        paper_id = paper_id or generate_id("paper")
        self.logger.start_operation(f"Topic extraction: {paper_id}")
        
        with Timer() as timer:
            result = self.extract_topics(text)
        
        self.metrics.duration_seconds = timer.duration_seconds
        self.metrics.tokens_used = result.tokens_used
        self.metrics.items_processed = len(result.topics)
        
        output = ModuleOutput(
            task_id=task_id,
            module_id=self.MODULE_ID,
            status=ProcessingStatus.COMPLETED if result.success else ProcessingStatus.FAILED,
            result={
                "paper_id": paper_id,
                "topics": [self._topic_to_dict(t) for t in result.topics],
                "topic_count": len(result.topics),
                "main_theme": result.main_theme,
                "research_areas": result.research_areas,
            },
            metrics=self.metrics,
            errors=result.errors,
        )
        
        self.logger.end_operation(f"Topic extraction: {paper_id}", success=result.success)
        return output
    
    def extract_topics(self, text: str) -> TopicExtractionResult:
        if not text or len(text) < 100:
            return TopicExtractionResult(success=False, errors=["Text too short"])
        
        try:
            response = self.llm_client.extract_topics(text)
            if not response.success:
                return TopicExtractionResult(success=False, errors=[response.error or "LLM failed"])
            
            self.tokens_used += response.total_tokens
            parsed = self.llm_client.parse_json_response(response)
            
            if "error" in parsed:
                return TopicExtractionResult(success=False, errors=[parsed["error"]], tokens_used=response.total_tokens)
            
            topics = self._build_topics(parsed.get("topics", []))
            
            return TopicExtractionResult(
                success=True,
                topics=topics,
                main_theme=parsed.get("main_theme", ""),
                research_areas=parsed.get("research_areas", []),
                tokens_used=response.total_tokens
            )
        except Exception as e:
            return TopicExtractionResult(success=False, errors=[str(e)])
    
    def _build_topics(self, topics_data: List[Dict]) -> List[Topic]:
        topics = []
        for data in topics_data:
            topic = Topic(
                topic_id=generate_id("topic"),
                name=data.get("name", ""),
                keywords=data.get("keywords", []),
                confidence=float(data.get("confidence", 0.0)),
                description=data.get("description", ""),
                relevance_score=float(data.get("relevance_score", 0.0))
            )
            topics.append(topic)
        return topics
    
    def _topic_to_dict(self, topic: Topic) -> Dict:
        return {
            "topic_id": topic.topic_id,
            "name": topic.name,
            "keywords": topic.keywords,
            "confidence": topic.confidence,
            "description": topic.description
        }


def create_module(mock_mode: bool = True, **kwargs) -> TopicExtractor:
    return TopicExtractor(mock_mode=mock_mode, **kwargs)
