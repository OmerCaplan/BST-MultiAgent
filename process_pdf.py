#!/usr/bin/env python3
"""
BST Multi-Agent System - Process a PDF File
Usage: python process_pdf.py <path_to_pdf> [--real-api]
"""

import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

# Load .env file if it exists
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

from shared.types import ProcessingStatus
from shared.config import configure_for_testing


def process_pdf(pdf_path: str, mock_mode: bool = True):
    """Process a PDF file through the complete BST pipeline"""
    
    print("="*60)
    print("BST MULTI-AGENT PAPER ANALYSIS SYSTEM")
    print("="*60)
    
    # Check if file exists
    if not os.path.exists(pdf_path):
        print(f"\n❌ ERROR: File not found: {pdf_path}")
        print(f"   Current directory: {os.getcwd()}")
        print(f"   Looking for: {os.path.abspath(pdf_path)}")
        return False
    
    print(f"\n📄 Input: {pdf_path}")
    print(f"🔧 Mode: {'Mock (simulated LLM)' if mock_mode else 'Real API'}")
    print("-"*60)
    
    # Configure
    if mock_mode:
        configure_for_testing()
    
    # Step 1: Read PDF
    print("\n[1/6] 📖 Reading PDF...")
    from level3.M008_pdf_reader.logic import create_module as create_pdf_reader
    
    pdf_reader = create_pdf_reader()
    pdf_result = pdf_reader.process(pdf_path)
    
    if pdf_result.status != ProcessingStatus.COMPLETED:
        print(f"   ❌ Failed to read PDF: {pdf_result.errors}")
        return False
    
    text = pdf_result.result.get("text", "")
    page_count = pdf_result.result.get("page_count", 0)
    word_count = pdf_result.result.get("word_count", 0)
    
    print(f"   ✅ Pages: {page_count}, Words: {word_count}")
    print(f"   Preview: {text[:200]}..." if len(text) > 200 else f"   Preview: {text}")
    
    if not text or len(text) < 100:
        print(f"   ⚠️ Warning: Very little text extracted ({len(text)} chars)")
    
    # Step 2: Extract Metadata
    print("\n[2/6] 📋 Extracting metadata...")
    from level3.M009_metadata_extractor.logic import create_module as create_extractor
    
    extractor = create_extractor(mock_mode=mock_mode)
    metadata_result = extractor.process(text)
    
    metadata = metadata_result.result.get("metadata", {})
    print(f"   ✅ Title: {metadata.get('title', 'N/A')[:60]}...")
    print(f"   ✅ Authors: {len(metadata.get('authors', []))} found")
    print(f"   ✅ Keywords: {metadata.get('keywords', [])[:5]}")
    print(f"   Tokens used: {metadata_result.result.get('tokens_used', 0)}")
    
    # Step 3: Check Quality
    print("\n[3/6] 🔍 Checking quality...")
    from level3.M010_quality_checker.logic import create_module as create_checker
    
    checker = create_checker(mock_mode=mock_mode)
    quality_result = checker.process(metadata)
    
    quality_report = quality_result.result.get("quality_report", {})
    print(f"   ✅ Score: {quality_report.get('overall_score', 0):.2f}")
    print(f"   ✅ Level: {quality_report.get('quality_level', 'N/A')}")
    print(f"   ✅ Passed: {quality_report.get('passed', False)}")
    
    # Step 4: Validate Format
    print("\n[4/6] ✓ Validating format...")
    from level3.M011_format_validator.logic import create_module as create_validator
    
    validator = create_validator()
    validation_result = validator.process(metadata)
    
    is_valid = validation_result.result.get("is_valid", False)
    print(f"   ✅ Valid: {is_valid}")
    
    # Step 5: Analyze Citations
    print("\n[5/6] 📚 Analyzing citations...")
    from level3.M012_citation_analyzer.logic import create_module as create_citation
    
    citation_analyzer = create_citation(mock_mode=mock_mode)
    citation_result = citation_analyzer.process(text)
    
    citations = citation_result.result.get("citations", [])
    print(f"   ✅ Citations found: {len(citations)}")
    for cite in citations[:3]:
        print(f"      - {cite.get('title', 'Unknown')[:50]}")
    
    # Step 6: Extract Topics
    print("\n[6/6] 🏷️ Extracting topics...")
    from level3.M013_topic_extractor.logic import create_module as create_topic
    
    topic_extractor = create_topic(mock_mode=mock_mode)
    topic_result = topic_extractor.process(text)
    
    topics = topic_result.result.get("topics", [])
    main_theme = topic_result.result.get("main_theme", "N/A")
    print(f"   ✅ Main theme: {main_theme}")
    print(f"   ✅ Topics: {len(topics)}")
    for topic in topics[:3]:
        print(f"      - {topic.get('name', 'Unknown')}")
    
    # Summary
    print("\n" + "="*60)
    print("📊 PROCESSING COMPLETE!")
    print("="*60)
    print(f"""
    📄 File: {os.path.basename(pdf_path)}
    📖 Pages: {page_count}
    📝 Words: {word_count}
    
    📋 Metadata:
       Title: {metadata.get('title', 'N/A')[:50]}...
       Authors: {len(metadata.get('authors', []))}
       
    🔍 Quality: {quality_report.get('quality_level', 'N/A')} ({quality_report.get('overall_score', 0):.2f})
    ✓ Valid: {is_valid}
    📚 Citations: {len(citations)}
    🏷️ Topics: {len(topics)}
    """)
    
    return True


def main():
    if len(sys.argv) < 2:
        print("Usage: python process_pdf.py <path_to_pdf> [--real-api]")
        print("\nExamples:")
        print("  python process_pdf.py paper.pdf")
        print("  python process_pdf.py /path/to/paper.pdf --real-api")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    mock_mode = "--real-api" not in sys.argv
    
    success = process_pdf(pdf_path, mock_mode=mock_mode)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
