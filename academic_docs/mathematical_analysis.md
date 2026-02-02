# Mathematical Analysis: BST Multi-Agent System

## 1. Binary Spanning Tree Architecture Analysis

### 1.1 Tree Structure Properties

The system implements a **perfect binary tree** with the following mathematical properties:

**Tree Parameters:**
- Height (h) = 4 levels (0-3)
- Total nodes (N) = 2^h - 1 = 2^4 - 1 = **15 nodes**
- Leaf nodes = 2^(h-1) = 2^3 = **8 nodes**
- Internal nodes = N - leaves = 15 - 8 = **7 nodes**

**Node Distribution by Level:**
| Level | Count | Formula | Nodes |
|-------|-------|---------|-------|
| 0 (Root) | 1 | 2^0 | M001 |
| 1 (Managers) | 2 | 2^1 | M002, M003 |
| 2 (Coordinators) | 4 | 2^2 | M004-M007 |
| 3 (Workers) | 8 | 2^3 | M008-M015 |

### 1.2 Path Length Analysis

**Average Path Length (APL):**
```
APL = Σ(level × nodes_at_level) / total_nodes
APL = (0×1 + 1×2 + 2×4 + 3×8) / 15
APL = (0 + 2 + 8 + 24) / 15
APL = 34 / 15 ≈ 2.27
```

**Maximum Path Length:** 3 (root to any leaf)

**Communication Complexity:**
- Messages per paper: O(N) = O(15)
- Parallel paths: 2 (left/right subtrees)

### 1.3 Spanning Tree Optimization

For a connected graph G with n vertices, a spanning tree has exactly n-1 edges.

**Our BST:**
- Vertices (modules): 15
- Edges (connections): 14
- This is optimal for full connectivity

**Advantage over fully connected graph:**
- Fully connected: n(n-1)/2 = 15×14/2 = 105 edges
- BST: 14 edges
- **Reduction: 86.7% fewer connections**

---

## 2. Token Budget Allocation Analysis

### 2.1 Budget Distribution

**Total Budget:** 200,000 tokens

**Allocation Strategy:** Weighted by computational requirements

| Module Type | Count | Per Module | Total | Percentage |
|-------------|-------|------------|-------|------------|
| Root (M001) | 1 | 20,000 | 20,000 | 10% |
| Managers (M002-M003) | 2 | 15,000 | 30,000 | 15% |
| Coordinators (M004-M007) | 4 | 10,000 | 40,000 | 20% |
| Workers (M008-M015) | 8 | 13,750 | 110,000 | 55% |
| **TOTAL** | **15** | - | **200,000** | **100%** |

### 2.2 LLM vs Non-LLM Module Distribution

**LLM-Using Modules (5):**
- M009: Metadata Extractor (13,750 tokens)
- M010: Quality Checker (13,750 tokens)
- M012: Citation Analyzer (13,750 tokens)
- M013: Topic Extractor (13,750 tokens)
- M015: Report Generator (13,750 tokens)

**Non-LLM Modules (10):**
- M001, M002, M003, M004, M005, M006, M007 (orchestration)
- M008: PDF Reader (file I/O)
- M011: Format Validator (rule-based)
- M014: Database Writer (SQLite)

**LLM Token Utilization:**
```
LLM modules total: 5 × 13,750 = 68,750 tokens (34.4%)
Non-LLM reserved: 131,250 tokens (65.6% - buffer for retries/expansion)
```

### 2.3 Token Efficiency Formula

**Expected tokens per paper:**
```
T_paper = T_metadata + T_quality + T_citations + T_topics + T_report
T_paper ≈ 2,000 + 1,000 + 2,500 + 1,500 + 2,000
T_paper ≈ 9,000 tokens/paper
```

**Maximum papers with budget:**
```
Max_papers = Total_Budget / T_paper
Max_papers = 200,000 / 9,000 ≈ 22 papers
```

---

## 3. Complexity Analysis

### 3.1 Time Complexity

**Single Paper Processing:**
```
T(n) = T_pdf + T_metadata + T_validation + T_analysis + T_storage
T(n) = O(p) + O(t) + O(1) + O(c+k) + O(1)

Where:
- p = number of PDF pages
- t = text length
- c = number of citations
- k = number of keywords
```

**Overall: O(p + t + c + k) ≈ O(n) where n = paper size**

**Batch Processing (b papers):**
```
T(b) = b × T(n) = O(b × n)
With parallelization: O(b × n / p_workers)
```

### 3.2 Space Complexity

**Memory per paper:**
```
S(n) = S_text + S_metadata + S_citations + S_topics + S_report
S(n) = O(t) + O(a) + O(c) + O(k) + O(r)

Where:
- t = text size
- a = author count
- c = citation count
- k = keyword/topic count
- r = report size
```

**Database Storage:**
```
S_db = Σ(S_paper) for all papers
S_db = O(N × avg_paper_size)
```

### 3.3 Message Passing Complexity

**Messages per paper processing:**
```
M = 2 × (internal_nodes) = 2 × 7 = 14 messages
(Down-pass: 7, Up-pass: 7)
```

**Parallel Efficiency:**
```
Speedup = T_sequential / T_parallel
Speedup = 15 / (h + max_leaves/cores)
Speedup = 15 / (4 + 8/4) = 15 / 6 = 2.5x
```

---

## 4. Reliability Analysis

### 4.1 Fault Tolerance

**Single Node Failure Impact:**
- Leaf failure: 1/15 = 6.7% of system
- Coordinator failure: 2/15 = 13.3% (affects 2 leaves)
- Manager failure: 4/15 = 26.7% (affects half tree)
- Root failure: 100% (critical)

**Mean Time Between Failures (MTBF):**
```
System_MTBF = Component_MTBF / N
Assuming Component_MTBF = 10,000 operations
System_MTBF = 10,000 / 15 ≈ 667 operations
```

### 4.2 Error Recovery

**Retry Strategy:**
- Max retries per module: 3
- Retry delay: 1.0s × attempt_number
- Total retry time: 1 + 2 + 3 = 6 seconds max

**Success Probability with Retries:**
```
P(success) = 1 - P(failure)^retries
If P(single_failure) = 0.1:
P(success) = 1 - 0.1^3 = 1 - 0.001 = 0.999 (99.9%)
```

---

## 5. Scalability Analysis

### 5.1 Horizontal Scaling

**Adding More Workers:**
- Current: 8 workers (level 3)
- Extended: 16 workers → requires adding level 4
- New total: 2^5 - 1 = 31 nodes

**Scaling Formula:**
```
Workers(h) = 2^(h-1)
Total(h) = 2^h - 1

For 16 workers: h = 5, Total = 31 nodes
For 32 workers: h = 6, Total = 63 nodes
```

### 5.2 Throughput Analysis

**Current Throughput:**
```
Papers/hour = 60 / avg_processing_time(minutes)
If avg = 2 minutes/paper:
Throughput = 60 / 2 = 30 papers/hour
```

**With Parallelization:**
```
Parallel_throughput = Sequential × min(workers, cores)
= 30 × 4 = 120 papers/hour (theoretical max)
```

---

## 6. Key Mathematical Findings

1. **Optimal Node Count:** 15 nodes provides best balance of parallelism and overhead
2. **Token Efficiency:** ~34% of budget allocated to LLM operations
3. **Path Efficiency:** Average path length of 2.27 ensures fast communication
4. **Reliability:** 99.9% success rate with retry mechanism
5. **Scalability:** Linear scaling with document count, sub-linear with parallelization

---

## 7. Formulas Reference

| Metric | Formula | Value |
|--------|---------|-------|
| Total Nodes | 2^h - 1 | 15 |
| Leaf Nodes | 2^(h-1) | 8 |
| Average Path | Σ(l×n_l)/N | 2.27 |
| Tokens/Paper | Σ(module_tokens) | ~9,000 |
| Max Papers | Budget/Tokens_per | ~22 |
| Message Count | 2×(N-leaves) | 14 |
| Retry Success | 1 - p^r | 99.9% |
