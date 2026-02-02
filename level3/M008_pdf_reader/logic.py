"""
M008 - PDF Reader Module
Level: 3 (Worker/Leaf)
Parent: M004 (Extraction Coordinator)

Extracts raw text content from PDF files.
No LLM usage - pure file I/O operations.
"""

import os
import sys
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from datetime import datetime

# Add parent paths for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from shared.types import ProcessingStatus, ProcessingMetrics, ModuleOutput
from shared.logger import get_logger
from shared.utils import Timer, count_words, clean_text, file_hash, generate_id

# Try to import PDF libraries
try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False

try:
    from pypdf import PdfReader
    PYPDF_AVAILABLE = True
except ImportError:
    PYPDF_AVAILABLE = False


@dataclass
class PDFExtractionResult:
    """Result of PDF text extraction"""
    success: bool
    text: str = ""
    page_count: int = 0
    word_count: int = 0
    file_hash: str = ""
    extraction_method: str = ""
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class PDFReader:
    """
    PDF Reader Module (M008)
    
    Responsible for extracting raw text from PDF files.
    Uses pdfplumber as primary, pypdf as fallback.
    """
    
    MODULE_ID = "M008"
    MODULE_NAME = "PDF Reader"
    
    def __init__(self, log_level: str = "INFO"):
        self.logger = get_logger(self.MODULE_ID, level=log_level)
        self.metrics = ProcessingMetrics(module_id=self.MODULE_ID)
        
        # Check available libraries
        if not PDFPLUMBER_AVAILABLE and not PYPDF_AVAILABLE:
            self.logger.warning("No PDF library available. Install pdfplumber or pypdf.")
    
    def process(self, file_path: str) -> ModuleOutput:
        """
        Main processing entry point.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            ModuleOutput with extracted text and metrics
        """
        task_id = generate_id("task")
        self.logger.start_operation(f"Processing PDF: {file_path}")
        
        with Timer() as timer:
            result = self.extract_text(file_path)
        
        # Update metrics
        self.metrics.duration_seconds = timer.duration_seconds
        self.metrics.items_processed = 1 if result.success else 0
        self.metrics.errors_count = len(result.errors)
        
        # Create output
        output = ModuleOutput(
            task_id=task_id,
            module_id=self.MODULE_ID,
            status=ProcessingStatus.COMPLETED if result.success else ProcessingStatus.FAILED,
            result={
                "text": result.text,
                "page_count": result.page_count,
                "word_count": result.word_count,
                "file_hash": result.file_hash,
                "extraction_method": result.extraction_method,
                "pdf_metadata": result.metadata,
            },
            metrics=self.metrics,
            errors=result.errors,
        )
        
        self.logger.end_operation(f"Processing PDF: {file_path}", success=result.success)
        self.logger.log_metrics(
            pages=result.page_count,
            words=result.word_count,
            duration=f"{timer.duration_seconds:.2f}s"
        )
        
        return output
    
    def extract_text(self, file_path: str) -> PDFExtractionResult:
        """
        Extract text from a PDF file.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            PDFExtractionResult with extracted content
        """
        # Validate file
        validation = self._validate_file(file_path)
        if not validation["valid"]:
            return PDFExtractionResult(
                success=False,
                errors=validation["errors"]
            )
        
        # Calculate file hash
        try:
            fhash = file_hash(file_path)
        except Exception as e:
            fhash = ""
            self.logger.warning(f"Could not calculate file hash: {e}")
        
        # Try pdfplumber first (better text extraction)
        if PDFPLUMBER_AVAILABLE:
            result = self._extract_with_pdfplumber(file_path)
            if result.success:
                result.file_hash = fhash
                return result
            self.logger.warning("pdfplumber extraction failed, trying pypdf")
        
        # Fallback to pypdf
        if PYPDF_AVAILABLE:
            result = self._extract_with_pypdf(file_path)
            result.file_hash = fhash
            return result
        
        # No library available
        return PDFExtractionResult(
            success=False,
            errors=["No PDF extraction library available"]
        )
    
    def _validate_file(self, file_path: str) -> Dict[str, Any]:
        """Validate PDF file"""
        errors = []
        
        if not file_path:
            errors.append("File path is empty")
        elif not os.path.exists(file_path):
            errors.append(f"File not found: {file_path}")
        elif not os.path.isfile(file_path):
            errors.append(f"Not a file: {file_path}")
        elif not file_path.lower().endswith('.pdf'):
            errors.append(f"Not a PDF file: {file_path}")
        else:
            # Check file size (max 100MB)
            file_size = os.path.getsize(file_path)
            if file_size > 100 * 1024 * 1024:
                errors.append(f"File too large: {file_size / 1024 / 1024:.1f}MB (max 100MB)")
            elif file_size == 0:
                errors.append("File is empty")
        
        return {"valid": len(errors) == 0, "errors": errors}
    
    def _extract_with_pdfplumber(self, file_path: str) -> PDFExtractionResult:
        """Extract text using pdfplumber"""
        try:
            text_parts = []
            page_count = 0
            pdf_metadata = {}
            
            with pdfplumber.open(file_path) as pdf:
                page_count = len(pdf.pages)
                pdf_metadata = pdf.metadata or {}
                
                for page in pdf.pages:
                    page_text = page.extract_text() or ""
                    text_parts.append(page_text)
            
            full_text = "\n\n".join(text_parts)
            full_text = clean_text(full_text)
            
            return PDFExtractionResult(
                success=True,
                text=full_text,
                page_count=page_count,
                word_count=count_words(full_text),
                extraction_method="pdfplumber",
                metadata=pdf_metadata
            )
            
        except Exception as e:
            return PDFExtractionResult(
                success=False,
                errors=[f"pdfplumber error: {str(e)}"],
                extraction_method="pdfplumber"
            )
    
    def _extract_with_pypdf(self, file_path: str) -> PDFExtractionResult:
        """Extract text using pypdf"""
        try:
            text_parts = []
            pdf_metadata = {}
            
            reader = PdfReader(file_path)
            page_count = len(reader.pages)
            
            if reader.metadata:
                pdf_metadata = {
                    "title": reader.metadata.get("/Title", ""),
                    "author": reader.metadata.get("/Author", ""),
                    "subject": reader.metadata.get("/Subject", ""),
                    "creator": reader.metadata.get("/Creator", ""),
                }
            
            for page in reader.pages:
                page_text = page.extract_text() or ""
                text_parts.append(page_text)
            
            full_text = "\n\n".join(text_parts)
            full_text = clean_text(full_text)
            
            return PDFExtractionResult(
                success=True,
                text=full_text,
                page_count=page_count,
                word_count=count_words(full_text),
                extraction_method="pypdf",
                metadata=pdf_metadata
            )
            
        except Exception as e:
            return PDFExtractionResult(
                success=False,
                errors=[f"pypdf error: {str(e)}"],
                extraction_method="pypdf"
            )
    
    def get_metrics(self) -> ProcessingMetrics:
        """Get current metrics"""
        return self.metrics


def create_module(log_level: str = "INFO") -> PDFReader:
    """Factory function to create module instance"""
    return PDFReader(log_level=log_level)


# Allow direct execution for testing
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        reader = create_module()
        result = reader.process(sys.argv[1])
        print(f"Status: {result.status.value}")
        print(f"Pages: {result.result.get('page_count', 0)}")
        print(f"Words: {result.result.get('word_count', 0)}")
        print(f"Text preview: {result.result.get('text', '')[:500]}...")
    else:
        print("Usage: python logic.py <pdf_file>")
