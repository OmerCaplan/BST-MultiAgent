"""
Configuration Management for BST Multi-Agent System
Module: shared/config.py
"""

import os
from dataclasses import dataclass, field
from typing import Dict, Optional
from pathlib import Path


@dataclass
class LLMConfig:
    """LLM API configuration"""
    provider: str = "anthropic"
    model: str = "claude-sonnet-4-20250514"
    api_key: Optional[str] = None
    max_tokens: int = 4096
    temperature: float = 0.3
    mock_mode: bool = True  # Default to mock for development
    
    def __post_init__(self):
        if self.api_key is None:
            self.api_key = os.getenv("ANTHROPIC_API_KEY", "")


@dataclass
class DatabaseConfig:
    """Database configuration"""
    db_path: str = "paper_analysis.db"
    pool_size: int = 5
    timeout: int = 30
    
    def get_full_path(self, base_dir: str = ".") -> str:
        return str(Path(base_dir) / self.db_path)


@dataclass
class TokenBudget:
    """Token budget allocation per module"""
    total_budget: int = 200000
    allocations: Dict[str, int] = field(default_factory=lambda: {
        "M001": 20000,    # Root
        "M002": 15000,    # Input Manager
        "M003": 15000,    # Output Manager
        "M004": 10000,    # Extraction Coordinator
        "M005": 10000,    # Validation Coordinator
        "M006": 10000,    # Analysis Coordinator
        "M007": 10000,    # Storage Coordinator
        "M008": 13750,    # PDF Reader (no LLM)
        "M009": 13750,    # Metadata Extractor
        "M010": 13750,    # Quality Checker
        "M011": 13750,    # Format Validator (no LLM)
        "M012": 13750,    # Citation Analyzer
        "M013": 13750,    # Topic Extractor
        "M014": 13750,    # Database Writer (no LLM)
        "M015": 13750,    # Report Generator
    })
    
    def get_budget(self, module_id: str) -> int:
        return self.allocations.get(module_id, 10000)
    
    def get_remaining(self, module_id: str, used: int) -> int:
        return max(0, self.get_budget(module_id) - used)


@dataclass
class ProcessingConfig:
    """Processing configuration"""
    batch_size: int = 10
    max_retries: int = 3
    retry_delay_seconds: float = 1.0
    timeout_seconds: int = 300
    parallel_workers: int = 4


@dataclass
class LoggingConfig:
    """Logging configuration"""
    level: str = "INFO"
    log_dir: str = "logs"
    max_file_size_mb: int = 10
    backup_count: int = 5
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"


@dataclass
class SystemConfig:
    """Main system configuration"""
    project_name: str = "Paper Analysis BST System"
    version: str = "1.0.0"
    environment: str = "development"
    
    llm: LLMConfig = field(default_factory=LLMConfig)
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    token_budget: TokenBudget = field(default_factory=TokenBudget)
    processing: ProcessingConfig = field(default_factory=ProcessingConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)
    
    # Paths
    data_dir: str = "data"
    output_dir: str = "output"
    reports_dir: str = "reports"
    
    def ensure_directories(self):
        """Create necessary directories"""
        for dir_path in [self.data_dir, self.output_dir, self.reports_dir, self.logging.log_dir]:
            Path(dir_path).mkdir(parents=True, exist_ok=True)


# Global configuration instance
_config: Optional[SystemConfig] = None


def get_config() -> SystemConfig:
    """Get or create global configuration"""
    global _config
    if _config is None:
        _config = SystemConfig()
        _config.ensure_directories()
    return _config


def set_config(config: SystemConfig):
    """Set global configuration"""
    global _config
    _config = config


def configure_for_testing() -> SystemConfig:
    """Configure system for testing"""
    config = SystemConfig(
        environment="testing",
        llm=LLMConfig(mock_mode=True),
        database=DatabaseConfig(db_path=":memory:"),
    )
    set_config(config)
    return config


def configure_for_production(api_key: str) -> SystemConfig:
    """Configure system for production"""
    config = SystemConfig(
        environment="production",
        llm=LLMConfig(mock_mode=False, api_key=api_key),
    )
    config.ensure_directories()
    set_config(config)
    return config
