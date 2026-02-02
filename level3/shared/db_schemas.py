"""
Database Schemas for BST Multi-Agent System
Module: level3/shared/db_schemas.py

SQLite database schema and operations for paper analysis.
"""

import sqlite3
from datetime import datetime
from typing import Optional, List, Dict, Any
from pathlib import Path
from contextlib import contextmanager


# SQL Schema
SCHEMA_SQL = """
-- Papers table
CREATE TABLE IF NOT EXISTS papers (
    paper_id TEXT PRIMARY KEY,
    file_path TEXT,
    file_hash TEXT,
    title TEXT,
    abstract TEXT,
    publication_date TEXT,
    venue TEXT,
    doi TEXT,
    page_count INTEGER DEFAULT 0,
    word_count INTEGER DEFAULT 0,
    raw_text_preview TEXT,
    processing_status TEXT DEFAULT 'pending',
    quality_score REAL DEFAULT 0.0,
    quality_level TEXT DEFAULT 'unknown',
    is_valid INTEGER DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Authors table
CREATE TABLE IF NOT EXISTS authors (
    author_id INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id TEXT NOT NULL,
    name TEXT NOT NULL,
    email TEXT,
    affiliation TEXT,
    orcid TEXT,
    author_order INTEGER DEFAULT 0,
    FOREIGN KEY (paper_id) REFERENCES papers(paper_id) ON DELETE CASCADE
);

-- Keywords table
CREATE TABLE IF NOT EXISTS keywords (
    keyword_id INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id TEXT NOT NULL,
    keyword TEXT NOT NULL,
    FOREIGN KEY (paper_id) REFERENCES papers(paper_id) ON DELETE CASCADE
);

-- Citations table
CREATE TABLE IF NOT EXISTS citations (
    citation_id TEXT PRIMARY KEY,
    paper_id TEXT NOT NULL,
    cited_authors TEXT,
    cited_title TEXT,
    cited_year INTEGER,
    cited_venue TEXT,
    cited_doi TEXT,
    citation_type TEXT DEFAULT 'unknown',
    raw_text TEXT,
    context TEXT,
    FOREIGN KEY (paper_id) REFERENCES papers(paper_id) ON DELETE CASCADE
);

-- Topics table
CREATE TABLE IF NOT EXISTS topics (
    topic_id TEXT PRIMARY KEY,
    paper_id TEXT NOT NULL,
    name TEXT NOT NULL,
    keywords TEXT,
    confidence REAL DEFAULT 0.0,
    description TEXT,
    relevance_score REAL DEFAULT 0.0,
    FOREIGN KEY (paper_id) REFERENCES papers(paper_id) ON DELETE CASCADE
);

-- Quality reports table
CREATE TABLE IF NOT EXISTS quality_reports (
    report_id INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id TEXT NOT NULL UNIQUE,
    overall_score REAL DEFAULT 0.0,
    quality_level TEXT DEFAULT 'unknown',
    completeness_score REAL DEFAULT 0.0,
    accuracy_score REAL DEFAULT 0.0,
    issues TEXT,
    suggestions TEXT,
    passed INTEGER DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (paper_id) REFERENCES papers(paper_id) ON DELETE CASCADE
);

-- Validation results table
CREATE TABLE IF NOT EXISTS validation_results (
    validation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id TEXT NOT NULL UNIQUE,
    is_valid INTEGER DEFAULT 0,
    errors TEXT,
    warnings TEXT,
    field_status TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (paper_id) REFERENCES papers(paper_id) ON DELETE CASCADE
);

-- Processing metrics table
CREATE TABLE IF NOT EXISTS processing_metrics (
    metric_id INTEGER PRIMARY KEY AUTOINCREMENT,
    paper_id TEXT,
    module_id TEXT NOT NULL,
    start_time TEXT,
    end_time TEXT,
    duration_seconds REAL DEFAULT 0.0,
    tokens_used INTEGER DEFAULT 0,
    api_calls INTEGER DEFAULT 0,
    errors_count INTEGER DEFAULT 0,
    items_processed INTEGER DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (paper_id) REFERENCES papers(paper_id) ON DELETE CASCADE
);

-- Batch processing table
CREATE TABLE IF NOT EXISTS batch_processing (
    batch_id TEXT PRIMARY KEY,
    total_papers INTEGER DEFAULT 0,
    success_count INTEGER DEFAULT 0,
    failed_count INTEGER DEFAULT 0,
    skipped_count INTEGER DEFAULT 0,
    total_tokens_used INTEGER DEFAULT 0,
    total_duration_seconds REAL DEFAULT 0.0,
    status TEXT DEFAULT 'pending',
    errors TEXT,
    started_at TEXT,
    completed_at TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_papers_status ON papers(processing_status);
CREATE INDEX IF NOT EXISTS idx_papers_quality ON papers(quality_level);
CREATE INDEX IF NOT EXISTS idx_authors_paper ON authors(paper_id);
CREATE INDEX IF NOT EXISTS idx_citations_paper ON citations(paper_id);
CREATE INDEX IF NOT EXISTS idx_topics_paper ON topics(paper_id);
CREATE INDEX IF NOT EXISTS idx_metrics_module ON processing_metrics(module_id);
"""


class DatabaseManager:
    """Database manager for paper analysis system"""
    
    def __init__(self, db_path: str = "paper_analysis.db"):
        self.db_path = db_path
        self._ensure_database()
    
    def _ensure_database(self):
        """Ensure database and tables exist"""
        with self.get_connection() as conn:
            conn.executescript(SCHEMA_SQL)
    
    @contextmanager
    def get_connection(self):
        """Get database connection context manager"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def insert_paper(self, paper_data: Dict[str, Any]) -> str:
        """Insert a paper record"""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                INSERT INTO papers (
                    paper_id, file_path, file_hash, title, abstract,
                    publication_date, venue, doi, page_count, word_count,
                    raw_text_preview, processing_status, quality_score,
                    quality_level, is_valid
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                paper_data.get('paper_id'),
                paper_data.get('file_path'),
                paper_data.get('file_hash'),
                paper_data.get('title'),
                paper_data.get('abstract'),
                paper_data.get('publication_date'),
                paper_data.get('venue'),
                paper_data.get('doi'),
                paper_data.get('page_count', 0),
                paper_data.get('word_count', 0),
                paper_data.get('raw_text_preview'),
                paper_data.get('processing_status', 'pending'),
                paper_data.get('quality_score', 0.0),
                paper_data.get('quality_level', 'unknown'),
                1 if paper_data.get('is_valid') else 0
            ))
            return paper_data.get('paper_id')
    
    def insert_authors(self, paper_id: str, authors: List[Dict]) -> int:
        """Insert author records for a paper"""
        with self.get_connection() as conn:
            count = 0
            for i, author in enumerate(authors):
                conn.execute("""
                    INSERT INTO authors (paper_id, name, email, affiliation, orcid, author_order)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    paper_id,
                    author.get('name'),
                    author.get('email'),
                    author.get('affiliation'),
                    author.get('orcid'),
                    i
                ))
                count += 1
            return count
    
    def insert_keywords(self, paper_id: str, keywords: List[str]) -> int:
        """Insert keywords for a paper"""
        with self.get_connection() as conn:
            count = 0
            for keyword in keywords:
                conn.execute(
                    "INSERT INTO keywords (paper_id, keyword) VALUES (?, ?)",
                    (paper_id, keyword)
                )
                count += 1
            return count
    
    def insert_citations(self, paper_id: str, citations: List[Dict]) -> int:
        """Insert citations for a paper"""
        with self.get_connection() as conn:
            count = 0
            for citation in citations:
                conn.execute("""
                    INSERT INTO citations (
                        citation_id, paper_id, cited_authors, cited_title,
                        cited_year, cited_venue, cited_doi, citation_type,
                        raw_text, context
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    citation.get('citation_id'),
                    paper_id,
                    ','.join(citation.get('authors', [])) if isinstance(citation.get('authors'), list) else citation.get('authors'),
                    citation.get('title'),
                    citation.get('year'),
                    citation.get('venue'),
                    citation.get('doi'),
                    citation.get('citation_type', 'unknown'),
                    citation.get('raw_text'),
                    citation.get('context')
                ))
                count += 1
            return count
    
    def insert_topics(self, paper_id: str, topics: List[Dict]) -> int:
        """Insert topics for a paper"""
        with self.get_connection() as conn:
            count = 0
            for topic in topics:
                conn.execute("""
                    INSERT INTO topics (
                        topic_id, paper_id, name, keywords,
                        confidence, description, relevance_score
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    topic.get('topic_id'),
                    paper_id,
                    topic.get('name'),
                    ','.join(topic.get('keywords', [])) if isinstance(topic.get('keywords'), list) else topic.get('keywords'),
                    topic.get('confidence', 0.0),
                    topic.get('description'),
                    topic.get('relevance_score', 0.0)
                ))
                count += 1
            return count
    
    def insert_quality_report(self, paper_id: str, report: Dict) -> int:
        """Insert quality report for a paper"""
        import json
        with self.get_connection() as conn:
            cursor = conn.execute("""
                INSERT OR REPLACE INTO quality_reports (
                    paper_id, overall_score, quality_level,
                    completeness_score, accuracy_score,
                    issues, suggestions, passed
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                paper_id,
                report.get('overall_score', 0.0),
                report.get('quality_level', 'unknown'),
                report.get('completeness_score', 0.0),
                report.get('accuracy_score', 0.0),
                json.dumps(report.get('issues', [])),
                json.dumps(report.get('suggestions', [])),
                1 if report.get('passed') else 0
            ))
            return cursor.lastrowid
    
    def insert_validation_result(self, paper_id: str, result: Dict) -> int:
        """Insert validation result for a paper"""
        import json
        with self.get_connection() as conn:
            cursor = conn.execute("""
                INSERT OR REPLACE INTO validation_results (
                    paper_id, is_valid, errors, warnings, field_status
                ) VALUES (?, ?, ?, ?, ?)
            """, (
                paper_id,
                1 if result.get('is_valid') else 0,
                json.dumps(result.get('errors', [])),
                json.dumps(result.get('warnings', [])),
                json.dumps(result.get('field_status', {}))
            ))
            return cursor.lastrowid
    
    def insert_processing_metrics(self, metrics: Dict) -> int:
        """Insert processing metrics"""
        with self.get_connection() as conn:
            cursor = conn.execute("""
                INSERT INTO processing_metrics (
                    paper_id, module_id, start_time, end_time,
                    duration_seconds, tokens_used, api_calls,
                    errors_count, items_processed
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                metrics.get('paper_id'),
                metrics.get('module_id'),
                metrics.get('start_time'),
                metrics.get('end_time'),
                metrics.get('duration_seconds', 0.0),
                metrics.get('tokens_used', 0),
                metrics.get('api_calls', 0),
                metrics.get('errors_count', 0),
                metrics.get('items_processed', 0)
            ))
            return cursor.lastrowid
    
    def get_paper(self, paper_id: str) -> Optional[Dict]:
        """Get a paper by ID"""
        with self.get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM papers WHERE paper_id = ?",
                (paper_id,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_all_papers(self, status: Optional[str] = None) -> List[Dict]:
        """Get all papers, optionally filtered by status"""
        with self.get_connection() as conn:
            if status:
                cursor = conn.execute(
                    "SELECT * FROM papers WHERE processing_status = ?",
                    (status,)
                )
            else:
                cursor = conn.execute("SELECT * FROM papers")
            return [dict(row) for row in cursor.fetchall()]
    
    def get_paper_count(self) -> int:
        """Get total paper count"""
        with self.get_connection() as conn:
            cursor = conn.execute("SELECT COUNT(*) FROM papers")
            return cursor.fetchone()[0]
    
    def update_paper_status(self, paper_id: str, status: str):
        """Update paper processing status"""
        with self.get_connection() as conn:
            conn.execute(
                "UPDATE papers SET processing_status = ?, updated_at = ? WHERE paper_id = ?",
                (status, datetime.now().isoformat(), paper_id)
            )
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get database statistics"""
        with self.get_connection() as conn:
            stats = {}
            
            # Paper counts
            cursor = conn.execute("SELECT COUNT(*) FROM papers")
            stats['total_papers'] = cursor.fetchone()[0]
            
            cursor = conn.execute(
                "SELECT processing_status, COUNT(*) FROM papers GROUP BY processing_status"
            )
            stats['papers_by_status'] = dict(cursor.fetchall())
            
            cursor = conn.execute(
                "SELECT quality_level, COUNT(*) FROM papers GROUP BY quality_level"
            )
            stats['papers_by_quality'] = dict(cursor.fetchall())
            
            # Other counts
            cursor = conn.execute("SELECT COUNT(*) FROM citations")
            stats['total_citations'] = cursor.fetchone()[0]
            
            cursor = conn.execute("SELECT COUNT(*) FROM topics")
            stats['total_topics'] = cursor.fetchone()[0]
            
            cursor = conn.execute("SELECT COUNT(*) FROM authors")
            stats['total_authors'] = cursor.fetchone()[0]
            
            # Token usage
            cursor = conn.execute("SELECT SUM(tokens_used) FROM processing_metrics")
            result = cursor.fetchone()[0]
            stats['total_tokens_used'] = result if result else 0
            
            return stats
    
    def clear_all_data(self):
        """Clear all data from database (for testing)"""
        with self.get_connection() as conn:
            tables = ['processing_metrics', 'batch_processing', 'validation_results',
                     'quality_reports', 'topics', 'citations', 'keywords', 'authors', 'papers']
            for table in tables:
                conn.execute(f"DELETE FROM {table}")


def get_database_manager(db_path: str = "paper_analysis.db") -> DatabaseManager:
    """Get a database manager instance"""
    return DatabaseManager(db_path)


def initialize_database(db_path: str = "paper_analysis.db") -> DatabaseManager:
    """Initialize database and return manager"""
    manager = DatabaseManager(db_path)
    return manager


def verify_database(db_path: str) -> Dict[str, Any]:
    """Verify database integrity"""
    result = {"valid": True, "tables": [], "errors": []}
    
    try:
        manager = DatabaseManager(db_path)
        with manager.get_connection() as conn:
            cursor = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
            result["tables"] = [row[0] for row in cursor.fetchall()]
            
            expected_tables = ['papers', 'authors', 'keywords', 'citations',
                             'topics', 'quality_reports', 'validation_results',
                             'processing_metrics', 'batch_processing']
            
            for table in expected_tables:
                if table not in result["tables"]:
                    result["valid"] = False
                    result["errors"].append(f"Missing table: {table}")
    
    except Exception as e:
        result["valid"] = False
        result["errors"].append(str(e))
    
    return result
