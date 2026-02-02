#!/usr/bin/env python3
"""
Interactive CLI for BST Multi-Agent System
Allows you to test modules with your own input!
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from shared.config import configure_for_testing
configure_for_testing()


def print_menu():
    print("\n" + "="*60)
    print("BST MULTI-AGENT SYSTEM - Interactive Mode")
    print("="*60)
    print("\nChoose what to test:")
    print("  1. Extract metadata from text")
    print("  2. Check quality of metadata")
    print("  3. Analyze citations in text")
    print("  4. Extract topics from text")
    print("  5. Generate a report")
    print("  6. Run full pipeline on sample text")
    print("  7. Show system architecture")
    print("  8. Exit")
    print("-"*60)


def extract_metadata():
    print("\n📄 METADATA EXTRACTION (M009)")
    print("-"*40)
    print("Enter paper text (or press Enter for sample):")
    
    text = input("> ").strip()
    if not text:
        text = """
        Deep Learning for Image Recognition: A Survey
        
        John Smith, Jane Doe, Bob Wilson
        Stanford University, MIT
        
        Abstract
        This paper surveys deep learning methods for image recognition,
        covering CNNs, transformers, and attention mechanisms.
        We analyze performance on ImageNet and COCO benchmarks.
        
        Keywords: deep learning, image recognition, CNN, transformers
        """
        print("(Using sample text)")
    
    from level3.M009_metadata_extractor.logic import create_module
    extractor = create_module(mock_mode=True)
    result = extractor.process(text)
    
    print("\n✅ RESULT:")
    metadata = result.result.get('metadata', {})
    print(f"  Title: {metadata.get('title', 'N/A')}")
    print(f"  Authors: {[a.get('name') for a in metadata.get('authors', [])]}")
    print(f"  Keywords: {metadata.get('keywords', [])}")
    print(f"  Tokens used: {result.result.get('tokens_used', 0)}")


def check_quality():
    print("\n🔍 QUALITY CHECK (M010)")
    print("-"*40)
    
    metadata = {
        "title": "Sample Paper Title",
        "authors": [{"name": "Test Author", "affiliation": "University"}],
        "abstract": "This is a sample abstract for quality checking purposes.",
        "keywords": ["test", "sample"]
    }
    
    print("Checking quality of sample metadata...")
    print(f"  Title: {metadata['title']}")
    print(f"  Authors: {len(metadata['authors'])}")
    
    from level3.M010_quality_checker.logic import create_module
    checker = create_module(mock_mode=True)
    result = checker.process(metadata)
    
    report = result.result.get('quality_report', {})
    print("\n✅ QUALITY REPORT:")
    print(f"  Score: {report.get('overall_score', 0):.2f}/1.00")
    print(f"  Level: {report.get('quality_level', 'N/A')}")
    print(f"  Passed: {'Yes ✅' if report.get('passed') else 'No ❌'}")
    print(f"  Issues: {report.get('issues', [])}")


def analyze_citations():
    print("\n📚 CITATION ANALYSIS (M012)")
    print("-"*40)
    print("Enter text with citations (or press Enter for sample):")
    
    text = input("> ").strip()
    if not text:
        text = """
        Recent work by Smith et al. (2023) showed promising results.
        Building on Johnson (2022), we extend the methodology.
        Our approach follows Brown and White (2021) for preprocessing.
        The dataset from Chen et al. (2020) was used for evaluation.
        """
        print("(Using sample text)")
    
    from level3.M012_citation_analyzer.logic import create_module
    analyzer = create_module(mock_mode=True)
    result = analyzer.process(text)
    
    print("\n✅ CITATIONS FOUND:")
    print(f"  Count: {result.result.get('citation_count', 0)}")
    for i, cite in enumerate(result.result.get('citations', [])[:5]):
        print(f"  {i+1}. {cite.get('title', 'Unknown')} ({cite.get('year', 'N/A')})")


def extract_topics():
    print("\n🏷️ TOPIC EXTRACTION (M013)")
    print("-"*40)
    print("Enter text (or press Enter for sample):")
    
    text = input("> ").strip()
    if not text:
        text = """
        This research explores machine learning applications in healthcare.
        We focus on neural networks for medical image analysis and
        natural language processing for clinical text mining.
        The methodology combines deep learning with statistical methods.
        """
        print("(Using sample text)")
    
    from level3.M013_topic_extractor.logic import create_module
    extractor = create_module(mock_mode=True)
    result = extractor.process(text)
    
    print("\n✅ TOPICS EXTRACTED:")
    print(f"  Main Theme: {result.result.get('main_theme', 'N/A')}")
    print(f"  Topics Found: {result.result.get('topic_count', 0)}")
    for topic in result.result.get('topics', []):
        print(f"    - {topic.get('name')} (confidence: {topic.get('confidence', 0):.2f})")


def generate_report():
    print("\n📝 REPORT GENERATION (M015)")
    print("-"*40)
    
    paper_data = {
        "paper_id": "interactive_demo",
        "metadata": {
            "title": "Interactive Demo Paper",
            "authors": [{"name": "Demo User"}],
            "abstract": "This is a demo paper for testing.",
            "keywords": ["demo", "test"],
            "venue": "Demo Conference 2024"
        },
        "quality_score": 0.85,
        "quality_level": "high",
        "is_valid": True,
        "citations": [{"title": "Sample Citation"}],
        "topics": [{"name": "Demo Topic"}]
    }
    
    from level3.M015_report_generator.logic import create_module
    generator = create_module(mock_mode=True)
    result = generator.process(paper_data)
    
    report = result.result.get('report_content', '')
    print("\n✅ GENERATED REPORT:")
    print("-"*40)
    print(report[:800])
    if len(report) > 800:
        print("...\n[Report truncated - full length:", len(report), "chars]")


def run_full_pipeline():
    print("\n🚀 FULL PIPELINE (All Modules)")
    print("-"*40)
    
    sample_text = """
    Transformer Models for Scientific Text Analysis
    
    Alice Chen, Bob Martinez, Carol Johnson
    Google Research, Stanford University
    
    Abstract
    We present a novel approach using transformer models for analyzing
    scientific literature. Our method combines BERT embeddings with
    attention mechanisms for improved citation extraction and topic modeling.
    
    Keywords: transformers, NLP, scientific text, BERT
    
    1. Introduction
    Scientific text analysis has gained importance with the growth of
    academic publications. Building on Vaswani et al. (2017), we propose...
    
    References
    [1] Vaswani, A. et al. (2017). Attention Is All You Need.
    [2] Devlin, J. et al. (2019). BERT: Pre-training.
    """
    
    print("Processing sample academic paper through all modules...\n")
    
    # Step 1: Metadata
    print("Step 1/5: Extracting metadata...")
    from level3.M009_metadata_extractor.logic import create_module as create_m009
    m009 = create_m009(mock_mode=True)
    metadata_result = m009.process(sample_text)
    metadata = metadata_result.result.get('metadata', {})
    print(f"  ✅ Title: {metadata.get('title', 'N/A')[:50]}...")
    
    # Step 2: Quality
    print("Step 2/5: Checking quality...")
    from level3.M010_quality_checker.logic import create_module as create_m010
    m010 = create_m010(mock_mode=True)
    quality_result = m010.process(metadata)
    report = quality_result.result.get('quality_report', {})
    print(f"  ✅ Quality: {report.get('quality_level', 'N/A')} ({report.get('overall_score', 0):.2f})")
    
    # Step 3: Citations
    print("Step 3/5: Analyzing citations...")
    from level3.M012_citation_analyzer.logic import create_module as create_m012
    m012 = create_m012(mock_mode=True)
    citation_result = m012.process(sample_text)
    print(f"  ✅ Citations found: {citation_result.result.get('citation_count', 0)}")
    
    # Step 4: Topics
    print("Step 4/5: Extracting topics...")
    from level3.M013_topic_extractor.logic import create_module as create_m013
    m013 = create_m013(mock_mode=True)
    topic_result = m013.process(sample_text)
    print(f"  ✅ Topics found: {topic_result.result.get('topic_count', 0)}")
    
    # Step 5: Report
    print("Step 5/5: Generating report...")
    from level3.M015_report_generator.logic import create_module as create_m015
    m015 = create_m015(mock_mode=True)
    paper_data = {
        "paper_id": "pipeline_demo",
        "metadata": metadata,
        "quality_score": report.get('overall_score', 0),
        "citations": citation_result.result.get('citations', []),
        "topics": topic_result.result.get('topics', [])
    }
    report_result = m015.process(paper_data)
    print(f"  ✅ Report generated: {report_result.result.get('report_length', 0)} chars")
    
    print("\n" + "="*60)
    print("🎉 PIPELINE COMPLETE!")
    print("="*60)


def show_architecture():
    print("\n🏗️ SYSTEM ARCHITECTURE")
    print("="*60)
    print("""
    Binary Spanning Tree - 15 Modules, 4 Levels
    
    Level 0 (Root):
                        ┌─────────────────┐
                        │  M001           │
                        │  Orchestrator   │
                        └────────┬────────┘
                                 │
    Level 1 (Managers):          │
                    ┌────────────┴────────────┐
                    │                         │
              ┌─────┴─────┐             ┌─────┴─────┐
              │   M002    │             │   M003    │
              │Input Mgr  │             │Output Mgr │
              └─────┬─────┘             └─────┬─────┘
                    │                         │
    Level 2 (Coordinators):                   │
              ┌─────┴─────┐             ┌─────┴─────┐
              │           │             │           │
         ┌────┴───┐ ┌────┴───┐    ┌────┴───┐ ┌────┴───┐
         │ M004   │ │ M005   │    │ M006   │ │ M007   │
         │Extract │ │Validate│    │Analysis│ │Storage │
         └────┬───┘ └────┬───┘    └────┬───┘ └────┬───┘
              │          │             │          │
    Level 3 (Workers):   │             │          │
         ┌───┴───┐  ┌───┴───┐    ┌───┴───┐  ┌───┴───┐
         │       │  │       │    │       │  │       │
       M008    M009 M010  M011  M012  M013  M014  M015
       PDF    Meta  Qual  Format Cite Topic  DB   Report
       
    LLM Modules: M009, M010, M012, M013, M015 (5 total)
    Non-LLM:     M001-M008, M011, M014 (10 total)
    """)


def main():
    print("\n🌟 Welcome to the BST Multi-Agent Paper Analysis System!")
    
    while True:
        print_menu()
        choice = input("Enter choice (1-8): ").strip()
        
        if choice == '1':
            extract_metadata()
        elif choice == '2':
            check_quality()
        elif choice == '3':
            analyze_citations()
        elif choice == '4':
            extract_topics()
        elif choice == '5':
            generate_report()
        elif choice == '6':
            run_full_pipeline()
        elif choice == '7':
            show_architecture()
        elif choice == '8':
            print("\n👋 Goodbye!")
            break
        else:
            print("Invalid choice. Try 1-8.")
        
        input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()
