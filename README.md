# BST Multi-Agent Paper Analysis System

## Assignment 10: Binary Spanning Tree Multi-Agent Architecture

**Course:** LLMs and Multi-Agent Systems  
**Team:** OmerAndYogever (Omer Caplan & Yogev Cuperman)  
**Date:** January 2026

---

## 📋 Project Overview

This project implements a **Binary Spanning Tree (BST) Multi-Agent System** for academic paper analysis. The system processes PDF research papers through a hierarchical network of 15 autonomous AI agents, extracting metadata, analyzing citations, identifying topics, and generating comprehensive reports.

### Key Features

- **15-Node BST Architecture** across 4 hierarchical levels
- **5 LLM-Powered Modules** using Claude API for intelligent analysis
- **10 Non-LLM Modules** for efficient processing without API calls
- **200K Token Budget** management across all agents
- **Complete Processing Pipeline**: PDF → Extract → Validate → Analyze → Store → Report

---

## 🏗️ Architecture

### BST Structure (15 Nodes, 4 Levels)

```
Level 0 (Root):          M001 Orchestrator
                              │
Level 1 (Managers):      M002 Input ────────── M003 Output
                          │                      │
Level 2 (Coordinators): M004    M005          M006    M007
                         │  │    │  │          │  │    │  │
Level 3 (Workers):     M008 M009 M010 M011   M012 M013 M014 M015
```

### Module Overview

| Level | Module | Name | LLM | Function |
|-------|--------|------|-----|----------|
| 0 | M001 | Orchestrator | No | Root coordinator |
| 1 | M002 | Input Manager | No | Manages extraction/validation |
| 1 | M003 | Output Manager | No | Manages analysis/storage |
| 2 | M004 | Extraction Coordinator | No | Coordinates M008+M009 |
| 2 | M005 | Validation Coordinator | No | Coordinates M010+M011 |
| 2 | M006 | Analysis Coordinator | No | Coordinates M012+M013 |
| 2 | M007 | Storage Coordinator | No | Coordinates M014+M015 |
| 3 | M008 | PDF Reader | No | Extracts text from PDFs |
| 3 | M009 | Metadata Extractor | **Yes** | LLM-based metadata extraction |
| 3 | M010 | Quality Checker | **Yes** | LLM-based quality assessment |
| 3 | M011 | Format Validator | No | Rule-based validation |
| 3 | M012 | Citation Analyzer | **Yes** | LLM-based citation extraction |
| 3 | M013 | Topic Extractor | **Yes** | LLM-based topic identification |
| 3 | M014 | Database Writer | No | SQLite persistence |
| 3 | M015 | Report Generator | **Yes** | LLM-based report creation |

---

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/OmerCaplan/BST-MultiAgent.git
cd BST-MultiAgent

# Create virtual environment
uv venv
source .venv/bin/activate  # Linux/Mac
# or: .venv\Scripts\activate  # Windows

# Install dependencies
uv pip install -r requirements.txt
```

### Configuration

```bash
# Create .env file for API key (optional - mock mode available)
echo "ANTHROPIC_API_KEY=your-api-key-here" > .env
```

### Running the System

```python
# Process a single paper
from level0.M001_orchestrator.logic import create_module

orchestrator = create_module(mock_mode=True)
result = orchestrator.process_paper("path/to/paper.pdf")

print(f"Status: {result.status.value}")
print(f"Quality Score: {result.result.get('quality_score')}")
```

```bash
# Command line usage
python -m level0.M001_orchestrator.logic paper.pdf --mock
python -m level0.M001_orchestrator.logic ./papers/ --mock  # Process directory
```

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific module tests
pytest level3/M008_pdf_reader/tests/ -v
```

---

## 📁 Project Structure

```
paper-analysis-bst/
├── shared/                      # Shared infrastructure
│   ├── types.py                 # Data types and dataclasses
│   ├── config.py                # Configuration management
│   ├── utils.py                 # Utility functions
│   └── logger.py                # Logging infrastructure
│
├── level0/                      # Root level
│   └── M001_orchestrator/       # Main orchestrator
│
├── level1/                      # Manager level
│   ├── M002_input_manager/
│   └── M003_output_manager/
│
├── level2/                      # Coordinator level
│   ├── M004_extraction_coordinator/
│   ├── M005_validation_coordinator/
│   ├── M006_analysis_coordinator/
│   └── M007_storage_coordinator/
│
├── level3/                      # Worker level
│   ├── shared/                  # Level 3 shared modules
│   │   ├── llm_client.py        # Claude API wrapper
│   │   └── db_schemas.py        # Database schemas
│   ├── M008_pdf_reader/
│   ├── M009_metadata_extractor/
│   ├── M010_quality_checker/
│   ├── M011_format_validator/
│   ├── M012_citation_analyzer/
│   ├── M013_topic_extractor/
│   ├── M014_database_writer/
│   └── M015_report_generator/
│
├── academic_docs/               # Academic documentation
│   ├── mathematical_analysis.md
│   ├── optimization_comparison.md
│   └── ten_scenarios.md
│
├── requirements.txt
├── pytest.ini
└── README.md
```

---

## 📊 Token Budget Allocation

| Module Type | Count | Per Module | Total | % |
|-------------|-------|------------|-------|---|
| Root | 1 | 20,000 | 20,000 | 10% |
| Managers | 2 | 15,000 | 30,000 | 15% |
| Coordinators | 4 | 10,000 | 40,000 | 20% |
| Workers | 8 | 13,750 | 110,000 | 55% |
| **TOTAL** | **15** | - | **200,000** | **100%** |

**LLM Token Usage:** ~9,000 tokens per paper (5 LLM modules)

---

## 🧪 Testing

### Test Coverage

| Module | Tests | Coverage |
|--------|-------|----------|
| M008 | 15 | 95% |
| M009 | 12 | 90% |
| M010 | 10 | 88% |
| M011 | 8 | 92% |
| M012 | 6 | 85% |
| M013 | 6 | 85% |
| M014 | 5 | 88% |
| M015 | 6 | 85% |

### Running Tests

```bash
# Full test suite
pytest -v

# With coverage report
pytest --cov=. --cov-report=term-missing

# Specific module
pytest level3/M008_pdf_reader/tests/ -v
```

---

## 📖 Academic Documentation

### Available Documents

1. **Mathematical Analysis** (`academic_docs/mathematical_analysis.md`)
   - BST structure properties
   - Token budget allocation formulas
   - Complexity analysis
   - Reliability calculations

2. **Optimization Comparison** (`academic_docs/optimization_comparison.md`)
   - BST vs Linear Pipeline vs Star vs Mesh
   - Quantitative comparisons
   - Decision matrix

3. **Ten Scenarios** (`academic_docs/ten_scenarios.md`)
   - Detailed execution scenarios
   - Edge cases and stress tests
   - Performance metrics

---

## 🔧 Configuration Options

```python
from shared.config import SystemConfig, LLMConfig

config = SystemConfig(
    llm=LLMConfig(
        mock_mode=True,          # Use mock responses
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        temperature=0.3
    ),
    processing=ProcessingConfig(
        batch_size=10,
        max_retries=3,
        timeout_seconds=300
    )
)
```

---

## 📈 Performance Metrics

| Metric | Value |
|--------|-------|
| Processing Time (single paper) | 30-60 seconds |
| Batch Throughput | ~30 papers/hour |
| Token Efficiency | ~9,000 tokens/paper |
| Success Rate | >90% |
| Quality Detection Accuracy | >85% |

---

## 🤝 Contributing

This is an academic project for the LLMs and Multi-Agent Systems course.

**Team Members:**
- Omer Caplan
- Yogev Cuperman

---

## 📄 License

Academic use only. Part of M.Sc. Computer Science coursework.

---

## 🙏 Acknowledgments

- Course instructors for guidance on multi-agent architectures
- Anthropic for Claude API access
- The open-source Python community for excellent PDF processing libraries
