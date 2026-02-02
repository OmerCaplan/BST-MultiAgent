"""
Shared Utilities for BST Multi-Agent System
Module: shared/utils.py
"""

import re
import json
import hashlib
from datetime import datetime
from typing import Any, Dict, List, Optional, TypeVar
from pathlib import Path
import unicodedata

T = TypeVar('T')


def generate_id(prefix: str = "") -> str:
    """Generate a unique ID with optional prefix"""
    import uuid
    uid = str(uuid.uuid4())[:8]
    return f"{prefix}_{uid}" if prefix else uid


def timestamp_now() -> str:
    """Get current timestamp as ISO string"""
    return datetime.now().isoformat()


def file_hash(file_path: str) -> str:
    """Calculate MD5 hash of a file"""
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()


def text_hash(text: str) -> str:
    """Calculate MD5 hash of text"""
    return hashlib.md5(text.encode()).hexdigest()


def clean_text(text: str) -> str:
    """Clean and normalize text"""
    if not text:
        return ""
    # Normalize unicode
    text = unicodedata.normalize("NFKC", text)
    # Replace multiple whitespace with single space
    text = re.sub(r'\s+', ' ', text)
    # Remove control characters except newline
    text = ''.join(c for c in text if unicodedata.category(c) != 'Cc' or c == '\n')
    return text.strip()


def truncate_text(text: str, max_length: int = 500, suffix: str = "...") -> str:
    """Truncate text to maximum length"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def extract_year_from_text(text: str) -> Optional[int]:
    """Extract a 4-digit year from text"""
    match = re.search(r'\b(19|20)\d{2}\b', text)
    if match:
        return int(match.group())
    return None


def count_words(text: str) -> int:
    """Count words in text"""
    return len(text.split()) if text else 0


def safe_json_loads(json_str: str, default: Any = None) -> Any:
    """Safely parse JSON string"""
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return default if default is not None else {}


def safe_json_dumps(obj: Any, indent: int = 2) -> str:
    """Safely serialize to JSON string"""
    try:
        return json.dumps(obj, indent=indent, default=str)
    except (TypeError, ValueError):
        return "{}"


def ensure_list(value: Any) -> List:
    """Ensure value is a list"""
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def merge_dicts(base: Dict, override: Dict) -> Dict:
    """Deep merge two dictionaries"""
    result = base.copy()
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value)
        else:
            result[key] = value
    return result


def safe_get(data: Dict, *keys, default: Any = None) -> Any:
    """Safely get nested dictionary value"""
    for key in keys:
        if isinstance(data, dict):
            data = data.get(key, default)
        else:
            return default
    return data


def validate_file_path(path: str, must_exist: bool = True) -> bool:
    """Validate file path"""
    try:
        p = Path(path)
        if must_exist:
            return p.exists() and p.is_file()
        return True
    except Exception:
        return False


def get_file_extension(path: str) -> str:
    """Get file extension (lowercase, without dot)"""
    return Path(path).suffix.lower().lstrip('.')


def calculate_similarity(text1: str, text2: str) -> float:
    """Calculate simple word-based similarity between two texts"""
    if not text1 or not text2:
        return 0.0
    
    words1 = set(text1.lower().split())
    words2 = set(text2.lower().split())
    
    if not words1 or not words2:
        return 0.0
    
    intersection = len(words1 & words2)
    union = len(words1 | words2)
    
    return intersection / union if union > 0 else 0.0


def batch_items(items: List[T], batch_size: int) -> List[List[T]]:
    """Split items into batches"""
    return [items[i:i + batch_size] for i in range(0, len(items), batch_size)]


def format_duration(seconds: float) -> str:
    """Format duration in human readable format"""
    if seconds < 60:
        return f"{seconds:.2f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes}m {secs:.1f}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        return f"{hours}h {minutes}m"


def format_token_count(tokens: int) -> str:
    """Format token count with K suffix for thousands"""
    if tokens >= 1000:
        return f"{tokens/1000:.1f}K"
    return str(tokens)


class Timer:
    """Simple timer context manager"""
    
    def __init__(self):
        self.start_time: Optional[datetime] = None
        self.end_time: Optional[datetime] = None
    
    def __enter__(self):
        self.start_time = datetime.now()
        return self
    
    def __exit__(self, *args):
        self.end_time = datetime.now()
    
    @property
    def duration_seconds(self) -> float:
        if self.start_time and self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return 0.0
