"""
Logging Infrastructure for BST Multi-Agent System
Module: shared/logger.py
"""

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional
from logging.handlers import RotatingFileHandler


# ANSI color codes for terminal output
class Colors:
    RESET = "\033[0m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    GRAY = "\033[90m"


class ColoredFormatter(logging.Formatter):
    """Custom formatter with color support"""
    
    LEVEL_COLORS = {
        logging.DEBUG: Colors.GRAY,
        logging.INFO: Colors.GREEN,
        logging.WARNING: Colors.YELLOW,
        logging.ERROR: Colors.RED,
        logging.CRITICAL: Colors.MAGENTA,
    }
    
    def __init__(self, fmt: str, use_colors: bool = True):
        super().__init__(fmt)
        self.use_colors = use_colors
    
    def format(self, record: logging.LogRecord) -> str:
        if self.use_colors:
            color = self.LEVEL_COLORS.get(record.levelno, Colors.RESET)
            record.levelname = f"{color}{record.levelname}{Colors.RESET}"
            record.name = f"{Colors.CYAN}{record.name}{Colors.RESET}"
        return super().format(record)


class ModuleLogger:
    """Logger wrapper for BST modules"""
    
    def __init__(
        self,
        module_id: str,
        log_dir: str = "logs",
        level: str = "INFO",
        use_colors: bool = True
    ):
        self.module_id = module_id
        self.logger = logging.getLogger(module_id)
        self.logger.setLevel(getattr(logging, level.upper()))
        self.logger.handlers = []  # Clear existing handlers
        
        # Console handler with colors
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.DEBUG)
        console_fmt = "%(asctime)s | %(name)s | %(levelname)s | %(message)s"
        console_handler.setFormatter(ColoredFormatter(console_fmt, use_colors))
        self.logger.addHandler(console_handler)
        
        # File handler
        log_path = Path(log_dir)
        log_path.mkdir(parents=True, exist_ok=True)
        
        file_handler = RotatingFileHandler(
            log_path / f"{module_id}.log",
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(logging.DEBUG)
        file_fmt = "%(asctime)s | %(name)s | %(levelname)s | %(message)s"
        file_handler.setFormatter(logging.Formatter(file_fmt))
        self.logger.addHandler(file_handler)
        
        self._start_time: Optional[datetime] = None
        self._token_count = 0
        self._operation_count = 0
    
    def start_operation(self, operation_name: str):
        """Mark start of an operation"""
        self._start_time = datetime.now()
        self.logger.info(f"Starting: {operation_name}")
    
    def end_operation(self, operation_name: str, success: bool = True):
        """Mark end of an operation"""
        duration = 0.0
        if self._start_time:
            duration = (datetime.now() - self._start_time).total_seconds()
        
        status = "SUCCESS" if success else "FAILED"
        self.logger.info(f"Completed: {operation_name} [{status}] ({duration:.2f}s)")
        self._operation_count += 1
    
    def log_tokens(self, tokens_used: int, operation: str = ""):
        """Log token usage"""
        self._token_count += tokens_used
        msg = f"Tokens used: {tokens_used} (total: {self._token_count})"
        if operation:
            msg = f"{operation} - {msg}"
        self.logger.info(msg)
    
    def log_metrics(self, **metrics):
        """Log arbitrary metrics"""
        metrics_str = ", ".join(f"{k}={v}" for k, v in metrics.items())
        self.logger.info(f"Metrics: {metrics_str}")
    
    def debug(self, msg: str):
        self.logger.debug(msg)
    
    def info(self, msg: str):
        self.logger.info(msg)
    
    def warning(self, msg: str):
        self.logger.warning(msg)
    
    def error(self, msg: str):
        self.logger.error(msg)
    
    def critical(self, msg: str):
        self.logger.critical(msg)
    
    def exception(self, msg: str):
        self.logger.exception(msg)
    
    @property
    def total_tokens(self) -> int:
        return self._token_count
    
    @property
    def operation_count(self) -> int:
        return self._operation_count


# Global logger cache
_loggers: dict = {}


def get_logger(module_id: str, **kwargs) -> ModuleLogger:
    """Get or create a module logger"""
    if module_id not in _loggers:
        _loggers[module_id] = ModuleLogger(module_id, **kwargs)
    return _loggers[module_id]


def configure_root_logger(level: str = "INFO"):
    """Configure the root logger"""
    logging.basicConfig(
        level=getattr(logging, level.upper()),
        format="%(asctime)s | %(name)s | %(levelname)s | %(message)s"
    )
