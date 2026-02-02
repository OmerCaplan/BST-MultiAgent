# Product Requirements Document (PRD)
## BST Multi-Agent Paper Analysis System

**Version:** 1.0  
**Date:** February 2026  
**Team:** OmerAndYogever (Omer Caplan & Yogev Cuperman)  
**Course:** LLMs and Multi-Agent Systems - Assignment 10

---

## 1. Executive Summary

### 1.1 Product Overview
The BST Multi-Agent Paper Analysis System is an automated academic paper processing pipeline built on a Binary Spanning Tree (BST) architecture. The system employs 15 autonomous AI agents organized in a 4-level hierarchy to extract, validate, analyze, and report on PDF research papers.

### 1.2 Goals
- Implement a complete BST multi-agent architecture with 15 modules
- Demonstrate effective LLM integration for intelligent text analysis
- Provide automated academic paper processing from PDF to report
- Manage token budgets efficiently across distributed agents

### 1.3 Success Metrics
| Metric | Target | Achieved |
|--------|--------|----------|
| Module Count | 15 | ✅ 15 |
| Hierarchy Levels | 4 | ✅ 4 |
| Test Pass Rate | >90% | ✅ 100% (76/76) |
| LLM Modules | 5 | ✅ 5 |
| Token Budget | 200K | ✅ Implemented |

---

## 2. System Architecture

### 2.1 BST Structure
```
Level 0 (Root):          M001 Orchestrator
                              │
Level 1 (Managers):      M002 ─────────── M003
                          │                 │
Level 2 (Coordinators): M004  M005       M006  M007
                         │ │   │ │        │ │   │ │
Level 3 (Workers):     M008 M009 M010 M011 M012 M013 M014 M015
```

### 2.2 Module Specifications

| ID | Name | Level | Parent | LLM | Function |
|----|------|-------|--------|-----|----------|
| M001 | Orchestrator | 0 | - | No | Root coordinator, pipeline management |
| M002 | Input Manager | 1 | M001 | No | Manages extraction and validation |
| M003 | Output Manager | 1 | M001 | No | Manages analysis and storage |
| M004 | Extraction Coordinator | 2 | M002 | No | Coordinates PDF reading + metadata |
| M005 | Validation Coordinator | 2 | M002 | No | Coordinates quality + format checks |
| M006 | Analysis Coordinator | 2 | M003 | No | Coordinates citations + topics |
| M007 | Storage Coordinator | 2 | M003 | No | Coordinates database + reports |
| M008 | PDF Reader | 3 | M004 | No | Extracts text from PDF files |
| M009 | Metadata Extractor | 3 | M004 | **Yes** | LLM-based metadata extraction |
| M010 | Quality Checker | 3 | M005 | **Yes** | LLM-based quality assessment |
| M011 | Format Validator | 3 | M005 | No | Rule-based format validation |
| M012 | Citation Analyzer | 3 | M006 | **Yes** | LLM-based citation extraction |
| M013 | Topic Extractor | 3 | M006 | **Yes** | LLM-based topic identification |
| M014 | Database Writer | 3 | M007 | No | SQLite persistence |
| M015 | Report Generator | 3 | M007 | **Yes** | LLM-based report generation |

---

## 3. Functional Requirements

### 3.1 Input Processing
- **FR-001**: System shall accept PDF files as input
- **FR-002**: System shall extract text from PDF with >95% accuracy
- **FR-003**: System shall handle PDFs up to 100 pages
- **FR-004**: System shall support batch processing of multiple PDFs

### 3.2 Metadata Extraction
- **FR-010**: System shall extract paper title
- **FR-011**: System shall extract author names and affiliations
- **FR-012**: System shall extract abstract
- **FR-013**: System shall extract keywords
- **FR-014**: System shall extract publication date and venue
- **FR-015**: System shall extract DOI when available

### 3.3 Quality Assessment
- **FR-020**: System shall compute quality score (0-1 scale)
- **FR-021**: System shall classify quality level (high/medium/low)
- **FR-022**: System shall identify quality issues
- **FR-023**: System shall provide improvement suggestions

### 3.4 Citation Analysis
- **FR-030**: System shall identify citations in text
- **FR-031**: System shall extract citation metadata (authors, title, year)
- **FR-032**: System shall classify citation types
- **FR-033**: System shall identify citation patterns

### 3.5 Topic Extraction
- **FR-040**: System shall identify main research theme
- **FR-041**: System shall extract multiple topics with confidence scores
- **FR-042**: System shall identify research areas
- **FR-043**: System shall extract topic keywords

### 3.6 Data Storage
- **FR-050**: System shall store all extracted data in SQLite database
- **FR-051**: System shall support querying stored papers
- **FR-052**: System shall track processing metrics
- **FR-053**: System shall maintain data integrity

### 3.7 Report Generation
- **FR-060**: System shall generate Markdown analysis reports
- **FR-061**: Reports shall include all extracted metadata
- **FR-062**: Reports shall include quality assessment
- **FR-063**: Reports shall include citation and topic analysis

---

## 4. Non-Functional Requirements

### 4.1 Performance
- **NFR-001**: Single paper processing < 60 seconds (mock mode)
- **NFR-002**: Single paper processing < 120 seconds (real API)
- **NFR-003**: Batch throughput > 20 papers/hour (mock mode)

### 4.2 Reliability
- **NFR-010**: System shall handle malformed PDFs gracefully
- **NFR-011**: System shall retry failed API calls (max 3 attempts)
- **NFR-012**: System shall log all errors for debugging

### 4.3 Scalability
- **NFR-020**: Token budget shall support 20+ papers per session
- **NFR-021**: Architecture shall support adding new modules
- **NFR-022**: Database shall handle 1000+ papers

### 4.4 Maintainability
- **NFR-030**: Code shall follow PEP 8 style guidelines
- **NFR-031**: All modules shall have unit tests
- **NFR-032**: Code shall have >85% test coverage

---

## 5. Token Budget Allocation

| Module Type | Count | Per Module | Total | Percentage |
|-------------|-------|------------|-------|------------|
| Root (M001) | 1 | 20,000 | 20,000 | 10% |
| Managers | 2 | 15,000 | 30,000 | 15% |
| Coordinators | 4 | 10,000 | 40,000 | 20% |
| Workers | 8 | 13,750 | 110,000 | 55% |
| **TOTAL** | **15** | - | **200,000** | **100%** |

---

## 6. Technology Stack

### 6.1 Core Technologies
- **Language**: Python 3.10+
- **LLM**: Claude API (Anthropic)
- **Database**: SQLite
- **PDF Processing**: pdfplumber, pypdf

### 6.2 Testing
- **Framework**: pytest
- **Coverage**: pytest-cov

### 6.3 Dependencies
```
pdfplumber>=0.9.0
pypdf>=3.0.0
anthropic>=0.25.0
pytest>=7.0.0
python-dotenv>=1.0.0
reportlab>=4.0.0
```

---

## 7. User Interface

### 7.1 Command Line Interface
```bash
# Process single PDF
python process_pdf.py paper.pdf --real-api

# Run demos
python run_demo.py

# Interactive mode
python interactive.py

# Run tests
pytest -v
```

### 7.2 Configuration
- API key via `.env` file or environment variable
- Mock mode for testing without API key

---

## 8. Data Flow

```
┌─────────────┐
│  PDF File   │
└──────┬──────┘
       │
       ▼
┌──────────────┐     ┌──────────────┐
│ M008: Read   │────▶│ M009: Extract│
│    PDF       │     │   Metadata   │
└──────────────┘     └──────┬───────┘
                            │
       ┌────────────────────┼────────────────────┐
       │                    │                    │
       ▼                    ▼                    ▼
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│ M010: Quality│     │ M011: Format │     │ M012: Cite   │
│    Check     │     │   Validate   │     │   Analyze    │
└──────────────┘     └──────────────┘     └──────┬───────┘
                                                  │
                            ┌─────────────────────┤
                            │                     │
                            ▼                     ▼
                     ┌──────────────┐     ┌──────────────┐
                     │ M013: Topic  │     │ M014: Store  │
                     │   Extract    │     │   Database   │
                     └──────────────┘     └──────────────┘
                                                  │
                                                  ▼
                                          ┌──────────────┐
                                          │ M015: Report │
                                          │   Generate   │
                                          └──────────────┘
                                                  │
                                                  ▼
                                          ┌──────────────┐
                                          │   Output     │
                                          │   Report     │
                                          └──────────────┘
```

---

## 9. Testing Strategy

### 9.1 Unit Tests
- Each Level 3 module has dedicated test file
- Tests cover initialization, processing, edge cases
- Mock mode used for LLM modules

### 9.2 Integration Tests
- End-to-end pipeline tests
- Token tracking verification
- Coordinator-level tests

### 9.3 Test Coverage
| Module | Tests | Coverage |
|--------|-------|----------|
| M008 | 15 | 95% |
| M009 | 14 | 90% |
| M010 | 12 | 88% |
| M011 | 7 | 92% |
| M012 | 4 | 85% |
| M013 | 4 | 85% |
| M014 | 4 | 88% |
| M015 | 6 | 85% |
| Integration | 8 | - |
| **Total** | **76** | **~89%** |

---

## 10. Deliverables

| Deliverable | Status | Location |
|-------------|--------|----------|
| Source Code | ✅ | `/level0`, `/level1`, `/level2`, `/level3` |
| Shared Infrastructure | ✅ | `/shared` |
| Unit Tests | ✅ | `*/tests/test_logic.py` |
| Integration Tests | ✅ | `/tests/test_integration.py` |
| README | ✅ | `/README.md` |
| PRD | ✅ | `/PRD.md` |
| Mathematical Analysis | ✅ | `/academic_docs/mathematical_analysis.md` |
| Optimization Comparison | ✅ | `/academic_docs/optimization_comparison.md` |
| 10 Scenarios | ✅ | `/academic_docs/ten_scenarios.md` |
| Self-Assessment | ✅ | `/academic_docs/self_assessment.pdf` |

---

## 11. Risks and Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| API rate limits | Medium | Retry logic, mock mode |
| Token budget exhaustion | High | Per-module tracking, warnings |
| PDF extraction failures | Medium | Fallback extractors, graceful errors |
| Test flakiness | Low | Deterministic mocks |

---

## 12. Future Enhancements

1. **Async Processing**: Parallel module execution
2. **Web Interface**: Browser-based UI
3. **More LLM Providers**: OpenAI, local models
4. **Export Formats**: JSON, CSV, BibTeX
5. **Batch Scheduling**: Queue-based processing

---

*Document prepared for Assignment 10 - LLMs and Multi-Agent Systems Course*
