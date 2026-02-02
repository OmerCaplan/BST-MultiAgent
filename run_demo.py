#!/usr/bin/env python3
"""
BST Multi-Agent Paper Analysis System - Demo Runner
Run this script to see the system in action!
"""

import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from shared.config import configure_for_testing
from shared.types import ProcessingStatus


def demo_single_module():
    """Demo: Run a single module (M009 Metadata Extractor)"""
    print("\n" + "="*60)
    print("DEMO 1: Single Module - Metadata Extraction")
    print("="*60)
    
    from level3.M009_metadata_extractor.logic import create_module
    
    sample_text = """
    Deep Learning for Natural Language Processing: A Comprehensive Survey
    
    Dr. John Smith¹, Jane Doe², Robert Johnson³
    ¹ MIT, ² Stanford University, ³ Google Research
    
    Abstract
    This paper presents a comprehensive survey of deep learning techniques
    applied to natural language processing tasks. We review transformer
    architectures, attention mechanisms, and pre-trained language models
    including BERT, GPT, and their variants.
    
    Keywords: deep learning, NLP, transformers, BERT, attention mechanism
    
    1. Introduction
    Natural language processing has been revolutionized by deep learning...
    """
    
    extractor = create_module(mock_mode=True)
    result = extractor.process(sample_text)
    
    print(f"\nStatus: {result.status.value}")
    print(f"Tokens Used: {result.result.get('tokens_used', 0)}")
    
    metadata = result.result.get('metadata', {})
    if metadata:
        print(f"\nExtracted Metadata:")
        print(f"  Title: {metadata.get('title', 'N/A')}")
        print(f"  Authors: {len(metadata.get('authors', []))} found")
        print(f"  Keywords: {metadata.get('keywords', [])}")
    
    return result.status == ProcessingStatus.COMPLETED


def demo_validation_pipeline():
    """Demo: Run validation modules (M010 + M011)"""
    print("\n" + "="*60)
    print("DEMO 2: Validation Pipeline (Quality Check + Format Validation)")
    print("="*60)
    
    from level3.M010_quality_checker.logic import create_module as create_checker
    from level3.M011_format_validator.logic import create_module as create_validator
    
    # Sample metadata to validate
    metadata = {
        "paper_id": "demo_001",
        "title": "Machine Learning Applications in Healthcare",
        "authors": [
            {"name": "Alice Smith", "affiliation": "Harvard Medical School"},
            {"name": "Bob Jones", "affiliation": "MIT"}
        ],
        "abstract": "This paper explores machine learning applications in healthcare, "
                   "focusing on diagnosis, treatment planning, and patient monitoring.",
        "keywords": ["machine learning", "healthcare", "diagnosis"],
        "publication_date": "2024",
        "doi": "10.1234/example.2024"
    }
    
    # Quality Check
    checker = create_checker(mock_mode=True)
    quality_result = checker.process(metadata)
    
    print(f"\nQuality Check:")
    print(f"  Status: {quality_result.status.value}")
    report = quality_result.result.get('quality_report', {})
    print(f"  Score: {report.get('overall_score', 0):.2f}")
    print(f"  Level: {report.get('quality_level', 'N/A')}")
    print(f"  Passed: {report.get('passed', False)}")
    
    # Format Validation
    validator = create_validator()
    validation_result = validator.process(metadata)
    
    print(f"\nFormat Validation:")
    print(f"  Status: {validation_result.status.value}")
    print(f"  Is Valid: {validation_result.result.get('is_valid', False)}")
    
    return quality_result.status == ProcessingStatus.COMPLETED


def demo_analysis_pipeline():
    """Demo: Run analysis modules (M012 + M013)"""
    print("\n" + "="*60)
    print("DEMO 3: Analysis Pipeline (Citations + Topics)")
    print("="*60)
    
    from level3.M012_citation_analyzer.logic import create_module as create_citation
    from level3.M013_topic_extractor.logic import create_module as create_topic
    
    sample_text = """
    Introduction
    Recent advances in deep learning have transformed NLP (Vaswani et al., 2017).
    The introduction of BERT (Devlin et al., 2019) marked a significant milestone.
    Building on transformer architectures (Brown et al., 2020), we propose...
    
    Our work extends the findings of Smith and Jones (2021) on attention mechanisms.
    Previous research by Johnson (2020) demonstrated the effectiveness of pre-training.
    
    Methodology
    We employ transfer learning techniques similar to Howard and Ruder (2018).
    """
    
    # Citation Analysis
    citation_analyzer = create_citation(mock_mode=True)
    citation_result = citation_analyzer.process(sample_text)
    
    print(f"\nCitation Analysis:")
    print(f"  Status: {citation_result.status.value}")
    print(f"  Citations Found: {citation_result.result.get('citation_count', 0)}")
    
    # Topic Extraction
    topic_extractor = create_topic(mock_mode=True)
    topic_result = topic_extractor.process(sample_text)
    
    print(f"\nTopic Extraction:")
    print(f"  Status: {topic_result.status.value}")
    print(f"  Topics Found: {topic_result.result.get('topic_count', 0)}")
    print(f"  Main Theme: {topic_result.result.get('main_theme', 'N/A')}")
    
    return citation_result.status == ProcessingStatus.COMPLETED


def demo_full_pipeline():
    """Demo: Run the complete pipeline through coordinators"""
    print("\n" + "="*60)
    print("DEMO 4: Full Pipeline (Coordinator Level)")
    print("="*60)
    
    from level2.M006_analysis_coordinator.logic import create_module
    
    paper_data = {
        "paper_id": "full_demo_001",
        "raw_text": """
        Artificial Intelligence in Modern Healthcare Systems
        
        This comprehensive study examines the application of AI technologies
        in healthcare settings. We analyze diagnostic systems, treatment
        recommendations, and patient monitoring solutions.
        
        Previous work by Chen et al. (2022) established foundational methods.
        Building on Thompson (2021), we extend the analysis to include...
        
        Keywords: AI, healthcare, diagnostics, machine learning
        """
    }
    
    coordinator = create_module(mock_mode=True)
    result = coordinator.process(paper_data)
    
    print(f"\nAnalysis Coordinator Result:")
    print(f"  Status: {result.status.value}")
    print(f"  Citations: {result.result.get('citation_count', 0)}")
    print(f"  Topics: {result.result.get('topic_count', 0)}")
    print(f"  Tokens Used: {result.result.get('tokens_used', 0)}")
    
    return result.status == ProcessingStatus.COMPLETED


def demo_database_and_report():
    """Demo: Database storage and report generation"""
    print("\n" + "="*60)
    print("DEMO 5: Storage & Report Generation")
    print("="*60)
    
    import tempfile
    from level3.M014_database_writer.logic import create_module as create_writer
    from level3.M015_report_generator.logic import create_module as create_reporter
    
    # Create temp database
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, "demo.db")
        
        paper_data = {
            "paper_id": "storage_demo_001",
            "file_path": "/demo/paper.pdf",
            "metadata": {
                "title": "Demo Paper for Testing",
                "authors": [{"name": "Test Author"}],
                "abstract": "This is a demo abstract.",
                "keywords": ["demo", "test"],
                "word_count": 5000
            },
            "citations": [
                {"citation_id": "c1", "title": "Cited Work 1", "year": 2023}
            ],
            "topics": [
                {"topic_id": "t1", "name": "Machine Learning", "confidence": 0.9}
            ],
            "quality_score": 0.85,
            "quality_level": "high",
            "is_valid": True
        }
        
        # Write to database
        writer = create_writer(db_path=db_path)
        write_result = writer.process(paper_data)
        
        print(f"\nDatabase Write:")
        print(f"  Status: {write_result.status.value}")
        records = write_result.result.get('records_written', {})
        print(f"  Papers: {records.get('papers', 0)}")
        print(f"  Authors: {records.get('authors', 0)}")
        print(f"  Citations: {records.get('citations', 0)}")
        
        # Generate report
        reporter = create_reporter(mock_mode=True)
        report_result = reporter.process(paper_data)
        
        print(f"\nReport Generation:")
        print(f"  Status: {report_result.status.value}")
        print(f"  Report Length: {report_result.result.get('report_length', 0)} chars")
        
        # Show report preview
        report = report_result.result.get('report_content', '')
        if report:
            print(f"\n  Report Preview (first 300 chars):")
            print("  " + "-"*40)
            print("  " + report[:300].replace('\n', '\n  '))
            print("  ...")
    
    return write_result.status == ProcessingStatus.COMPLETED


def run_tests():
    """Run the test suite"""
    print("\n" + "="*60)
    print("RUNNING TEST SUITE")
    print("="*60)
    
    import subprocess
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-v", "--tb=short"],
        cwd=Path(__file__).parent
    )
    return result.returncode == 0


def main():
    """Main demo runner"""
    print("="*60)
    print("BST MULTI-AGENT PAPER ANALYSIS SYSTEM")
    print("Demo & Test Runner")
    print("="*60)
    
    # Configure for testing (mock mode)
    configure_for_testing()
    
    results = []
    
    # Run demos
    results.append(("Single Module", demo_single_module()))
    results.append(("Validation Pipeline", demo_validation_pipeline()))
    results.append(("Analysis Pipeline", demo_analysis_pipeline()))
    results.append(("Full Pipeline", demo_full_pipeline()))
    results.append(("Storage & Report", demo_database_and_report()))
    
    # Summary
    print("\n" + "="*60)
    print("DEMO SUMMARY")
    print("="*60)
    
    for name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"  {name}: {status}")
    
    all_passed = all(r[1] for r in results)
    
    print("\n" + "-"*60)
    if all_passed:
        print("All demos completed successfully! ✅")
    else:
        print("Some demos failed. Check output above.")
    
    # Ask if user wants to run tests
    print("\n" + "="*60)
    print("Would you like to run the full test suite? (y/n)")
    print("="*60)
    
    try:
        response = input("> ").strip().lower()
        if response in ['y', 'yes']:
            run_tests()
    except EOFError:
        print("(Skipping interactive test prompt)")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
