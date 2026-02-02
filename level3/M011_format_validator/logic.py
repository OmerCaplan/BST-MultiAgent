"""
M011 - Format Validator Module
Level: 3 (Worker/Leaf)
Parent: M005 (Validation Coordinator)

Validates data format and schema compliance.
No LLM usage - rule-based validation.
"""

import sys
import re
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.types import ProcessingStatus, ProcessingMetrics, ModuleOutput, ValidationResult
from shared.logger import get_logger
from shared.utils import Timer, generate_id


@dataclass
class FormatValidationResult:
    success: bool
    validation: Optional[ValidationResult] = None
    errors: List[str] = field(default_factory=list)


class FormatValidator:
    MODULE_ID = "M011"
    MODULE_NAME = "Format Validator"
    
    REQUIRED_FIELDS = ["title", "authors"]
    OPTIONAL_FIELDS = ["abstract", "keywords", "publication_date", "venue", "doi"]
    
    def __init__(self, log_level: str = "INFO"):
        self.logger = get_logger(self.MODULE_ID, level=log_level)
        self.metrics = ProcessingMetrics(module_id=self.MODULE_ID)
    
    def process(self, metadata: Dict[str, Any]) -> ModuleOutput:
        task_id = generate_id("task")
        paper_id = metadata.get("paper_id", generate_id("paper"))
        self.logger.start_operation(f"Format validation: {paper_id}")
        
        with Timer() as timer:
            result = self.validate_format(metadata)
        
        self.metrics.duration_seconds = timer.duration_seconds
        self.metrics.items_processed = 1
        
        output = ModuleOutput(
            task_id=task_id,
            module_id=self.MODULE_ID,
            status=ProcessingStatus.COMPLETED,
            result={
                "paper_id": paper_id,
                "validation_result": self._validation_to_dict(result.validation) if result.validation else None,
                "is_valid": result.validation.is_valid if result.validation else False,
            },
            metrics=self.metrics,
            errors=result.errors,
        )
        
        self.logger.end_operation(f"Format validation: {paper_id}", success=result.success)
        return output
    
    def validate_format(self, metadata: Dict[str, Any]) -> FormatValidationResult:
        errors = []
        warnings = []
        field_status = {}
        
        # Check required fields
        for field in self.REQUIRED_FIELDS:
            value = metadata.get(field)
            if not value:
                errors.append(f"Missing required field: {field}")
                field_status[field] = False
            elif field == "title" and len(str(value)) < 5:
                errors.append("Title too short (min 5 characters)")
                field_status[field] = False
            elif field == "authors" and not isinstance(value, list):
                errors.append("Authors must be a list")
                field_status[field] = False
            elif field == "authors" and len(value) == 0:
                errors.append("Authors list is empty")
                field_status[field] = False
            else:
                field_status[field] = True
        
        # Check optional fields
        for field in self.OPTIONAL_FIELDS:
            value = metadata.get(field)
            if value:
                if field == "doi" and not self._validate_doi(str(value)):
                    warnings.append(f"Invalid DOI format: {value}")
                    field_status[field] = False
                elif field == "publication_date" and not self._validate_year(str(value)):
                    warnings.append(f"Invalid publication date: {value}")
                    field_status[field] = False
                elif field == "abstract" and len(str(value)) < 50:
                    warnings.append("Abstract is very short")
                    field_status[field] = True
                else:
                    field_status[field] = True
            else:
                field_status[field] = None
        
        # Validate author structure
        authors = metadata.get("authors", [])
        for i, author in enumerate(authors):
            if isinstance(author, dict):
                if not author.get("name"):
                    errors.append(f"Author {i+1} missing name")
            elif not isinstance(author, str):
                errors.append(f"Invalid author format at index {i}")
        
        is_valid = len(errors) == 0
        
        validation = ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
            field_status=field_status
        )
        
        return FormatValidationResult(success=True, validation=validation)
    
    def _validate_doi(self, doi: str) -> bool:
        pattern = r'^10\.\d{4,}/[^\s]+$'
        return bool(re.match(pattern, doi))
    
    def _validate_year(self, year_str: str) -> bool:
        try:
            year = int(year_str[:4])
            return 1900 <= year <= 2100
        except (ValueError, IndexError):
            return False
    
    def _validation_to_dict(self, validation: ValidationResult) -> Dict:
        return {
            "is_valid": validation.is_valid,
            "errors": validation.errors,
            "warnings": validation.warnings,
            "field_status": validation.field_status
        }


def create_module(**kwargs) -> FormatValidator:
    return FormatValidator(**kwargs)
