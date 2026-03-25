#!/usr/bin/env python3
"""
Quality Improvement Project - Research Article Management System
A local system for organizing, analyzing, and retrieving research articles
with comprehensive audit and integrity validation
"""

import sqlite3
import json
import re
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import argparse
import sys

# Import audit system if available
try:
    from audit_system import AuditManager
    AUDIT_AVAILABLE = True
except ImportError:
    AUDIT_AVAILABLE = False
    print("Warning: Audit system not available. Running without integrity validation.")

class ResearchArticleDB:
    def __init__(self, db_path: str = "research_articles.db", enable_audit: bool = True):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.enable_audit = enable_audit and AUDIT_AVAILABLE

        # Initialize audit system
        if self.enable_audit:
            self.audit_manager = AuditManager(db_path)
        else:
            self.audit_manager = None

        self.init_database()

    def init_database(self):
        """Initialize database schema"""
        cursor = self.conn.cursor()

        # Articles table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            authors TEXT,
            journal TEXT,
            year INTEGER,
            doi TEXT,
            url TEXT,
            abstract TEXT,
            full_text TEXT,
            keywords TEXT,
            methodology TEXT,
            findings TEXT,
            relevance_score INTEGER DEFAULT 0,
            category TEXT,
            file_path TEXT,
            hash_id TEXT UNIQUE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

        # Evidence extraction table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS evidence (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article_id INTEGER,
            evidence_type TEXT,
            content TEXT,
            page_reference TEXT,
            strength TEXT,
            relevance_category TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (article_id) REFERENCES articles (id)
        )
        """)

        # Tags table for flexible categorization
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS tags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article_id INTEGER,
            tag_name TEXT,
            tag_value TEXT,
            FOREIGN KEY (article_id) REFERENCES articles (id)
        )
        """)

        self.conn.commit()

    def add_article(self, article_data: Dict) -> int:
        """Add a new article to the database"""
        cursor = self.conn.cursor()

        # Generate unique hash for article
        content_for_hash = f"{article_data.get('title', '')}{article_data.get('authors', '')}{article_data.get('year', '')}"
        hash_id = hashlib.md5(content_for_hash.encode()).hexdigest()

        # Check if article already exists
        cursor.execute("SELECT id FROM articles WHERE hash_id = ?", (hash_id,))
        if cursor.fetchone():
            print(f"Article already exists: {article_data.get('title', 'Unknown')}")
            return cursor.fetchone()[0]

        # Insert new article
        cursor.execute("""
        INSERT INTO articles
        (title, authors, journal, year, doi, url, abstract, full_text,
         keywords, methodology, findings, category, file_path, hash_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            article_data.get('title'),
            article_data.get('authors'),
            article_data.get('journal'),
            article_data.get('year'),
            article_data.get('doi'),
            article_data.get('url'),
            article_data.get('abstract'),
            article_data.get('full_text'),
            article_data.get('keywords'),
            article_data.get('methodology'),
            article_data.get('findings'),
            article_data.get('category'),
            article_data.get('file_path'),
            hash_id
        ))

        article_id = cursor.lastrowid
        self.conn.commit()

        # Audit the article addition
        if self.audit_manager:
            audit_results = self.audit_manager.audit_article_addition(article_id, article_data)
            self._handle_audit_results(audit_results)

        return article_id

    def add_evidence(self, article_id: int, evidence_data: Dict):
        """Add evidence extracted from an article"""
        cursor = self.conn.cursor()
        cursor.execute("""
        INSERT INTO evidence
        (article_id, evidence_type, content, page_reference, strength, relevance_category, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            article_id,
            evidence_data.get('type'),
            evidence_data.get('content'),
            evidence_data.get('page_reference'),
            evidence_data.get('strength'),
            evidence_data.get('relevance_category'),
            evidence_data.get('notes')
        ))

        evidence_id = cursor.lastrowid
        self.conn.commit()

        # Audit evidence extraction
        if self.audit_manager:
            # Get article context for audit
            cursor.execute("SELECT * FROM articles WHERE id = ?", (article_id,))
            article_context = dict(cursor.fetchone())
            audit_results = self.audit_manager.audit_evidence_extraction(
                evidence_id, evidence_data, article_context
            )
            self._handle_audit_results(audit_results)

    def add_tag(self, article_id: int, tag_name: str, tag_value: str = ""):
        """Add a tag to an article"""
        cursor = self.conn.cursor()
        cursor.execute("""
        INSERT INTO tags (article_id, tag_name, tag_value)
        VALUES (?, ?, ?)
        """, (article_id, tag_name, tag_value))
        self.conn.commit()

    def search_articles(self, query: str = "", category: str = "", year_range: Tuple[int, int] = None) -> List[Dict]:
        """Search articles by various criteria"""
        cursor = self.conn.cursor()

        sql = "SELECT * FROM articles WHERE 1=1"
        params = []

        if query:
            sql += " AND (title LIKE ? OR abstract LIKE ? OR keywords LIKE ? OR full_text LIKE ?)"
            like_query = f"%{query}%"
            params.extend([like_query, like_query, like_query, like_query])

        if category:
            sql += " AND category = ?"
            params.append(category)

        if year_range:
            sql += " AND year BETWEEN ? AND ?"
            params.extend(year_range)

        sql += " ORDER BY relevance_score DESC, year DESC"

        cursor.execute(sql, params)
        return [dict(row) for row in cursor.fetchall()]

    def get_evidence_by_category(self, category: str) -> List[Dict]:
        """Get all evidence for a specific category"""
        cursor = self.conn.cursor()
        cursor.execute("""
        SELECT e.*, a.title, a.authors, a.year
        FROM evidence e
        JOIN articles a ON e.article_id = a.id
        WHERE e.relevance_category = ?
        ORDER BY e.strength DESC
        """, (category,))
        return [dict(row) for row in cursor.fetchall()]

    def get_article_summary(self, article_id: int) -> Dict:
        """Get complete article information including evidence"""
        cursor = self.conn.cursor()

        # Get article
        cursor.execute("SELECT * FROM articles WHERE id = ?", (article_id,))
        article = dict(cursor.fetchone())

        # Get evidence
        cursor.execute("SELECT * FROM evidence WHERE article_id = ?", (article_id,))
        article['evidence'] = [dict(row) for row in cursor.fetchall()]

        # Get tags
        cursor.execute("SELECT * FROM tags WHERE article_id = ?", (article_id,))
        article['tags'] = [dict(row) for row in cursor.fetchall()]

        return article

    def update_relevance_score(self, article_id: int, score: int):
        """Update relevance score for an article (1-5 scale)"""
        cursor = self.conn.cursor()
        cursor.execute("UPDATE articles SET relevance_score = ? WHERE id = ?", (score, article_id))
        self.conn.commit()

    def get_audit_report(self, article_id: int = None) -> str:
        """Get audit report for data integrity"""
        if self.audit_manager:
            return self.audit_manager.generate_audit_report(article_id)
        else:
            return "Audit system not available."

    def _handle_audit_results(self, audit_results: Dict):
        """Handle audit results and provide user feedback"""
        if not audit_results:
            return

        # Check for high-priority issues
        high_issues = []
        if 'integrity_issues' in audit_results:
            high_issues.extend([
                issue for issue in audit_results['integrity_issues']
                if issue.get('severity') in ['high', 'critical']
            ])

        if 'bias_flags' in audit_results:
            high_bias = [
                flag for flag in audit_results['bias_flags']
                if flag.get('confidence_level') in ['high', 'very_high']
            ]
            if high_bias:
                print(f"⚠️  BIAS WARNING: {len(high_bias)} potential bias indicators detected")

        if high_issues:
            print(f"🔴 DATA QUALITY WARNING: {len(high_issues)} high-priority issues detected")
            for issue in high_issues[:3]:  # Show first 3 issues
                print(f"   • {issue.get('issue', 'Unknown issue')}")

        # Show confidence assessment if available
        if 'confidence_assessment' in audit_results:
            confidence = audit_results['confidence_assessment']
            level = confidence.get('confidence_level', 'unknown')
            score = confidence.get('overall_score', 0)
            print(f"📊 Evidence Confidence: {level.upper()} ({score:.2f})")

    def close(self):
        """Close database connection"""
        if self.audit_manager:
            self.audit_manager.close()
        self.conn.close()


class ArticleAnalyzer:
    """Analyze articles and extract relevant information"""

    QI_CATEGORIES = [
        "problem_identification",
        "root_cause_analysis",
        "evidence_based_practice",
        "qi_methodology",
        "implementation_planning",
        "communication_flow",
        "global_perspective",
        "patient_outcomes",
        "safety_measures"
    ]

    QI_KEYWORDS = {
        "problem_identification": ["patient safety", "adverse events", "clinical problem", "quality issue", "patient harm"],
        "root_cause_analysis": ["root cause", "fishbone", "5 whys", "systems analysis", "causal factors"],
        "evidence_based_practice": ["evidence based", "best practice", "clinical guidelines", "systematic review", "meta-analysis"],
        "qi_methodology": ["PDSA", "plan-do-study-act", "lean", "six sigma", "quality improvement model"],
        "implementation_planning": ["implementation", "change management", "stakeholder engagement", "pilot program"],
        "communication_flow": ["communication", "organizational flow", "interdisciplinary", "team collaboration"],
        "global_perspective": ["international", "global health", "cross-cultural", "developing countries"],
        "patient_outcomes": ["patient outcomes", "clinical outcomes", "quality measures", "patient satisfaction"],
        "safety_measures": ["patient safety", "harm reduction", "safety culture", "error prevention"]
    }

    def analyze_text(self, text: str) -> Dict:
        """Analyze text content for QI-relevant information"""
        text_lower = text.lower()
        analysis = {
            "categories": [],
            "keywords_found": {},
            "methodology_indicators": [],
            "outcome_measures": []
        }

        # Check for QI categories
        for category, keywords in self.QI_KEYWORDS.items():
            found_keywords = [kw for kw in keywords if kw in text_lower]
            if found_keywords:
                analysis["categories"].append(category)
                analysis["keywords_found"][category] = found_keywords

        # Look for methodology indicators
        methodologies = ["randomized controlled trial", "systematic review", "meta-analysis",
                        "cohort study", "case-control", "qualitative study", "mixed methods"]
        for method in methodologies:
            if method in text_lower:
                analysis["methodology_indicators"].append(method)

        # Look for outcome measures
        outcomes = ["mortality", "morbidity", "length of stay", "readmission", "infection rate",
                   "patient satisfaction", "cost effectiveness", "quality of life"]
        for outcome in outcomes:
            if outcome in text_lower:
                analysis["outcome_measures"].append(outcome)

        return analysis

    def extract_evidence(self, text: str, article_id: int) -> List[Dict]:
        """Extract evidence snippets from article text"""
        evidence_list = []

        # Split text into paragraphs
        paragraphs = [p.strip() for p in text.split('\n') if p.strip()]

        for i, paragraph in enumerate(paragraphs):
            analysis = self.analyze_text(paragraph)

            if analysis["categories"]:
                for category in analysis["categories"]:
                    evidence_list.append({
                        "type": "textual_evidence",
                        "content": paragraph[:500],  # Limit length
                        "page_reference": f"Paragraph {i+1}",
                        "strength": "medium",
                        "relevance_category": category,
                        "notes": f"Keywords found: {', '.join(analysis['keywords_found'].get(category, []))}"
                    })

        return evidence_list


def main():
    parser = argparse.ArgumentParser(description='Quality Improvement Research Article Manager')
    parser.add_argument('command', choices=['add', 'search', 'evidence', 'summary', 'analyze'])
    parser.add_argument('--title', help='Article title')
    parser.add_argument('--authors', help='Article authors')
    parser.add_argument('--journal', help='Journal name')
    parser.add_argument('--year', type=int, help='Publication year')
    parser.add_argument('--category', help='Article category')
    parser.add_argument('--file', help='Path to article file')
    parser.add_argument('--text', help='Article text content')
    parser.add_argument('--query', help='Search query')
    parser.add_argument('--id', type=int, help='Article ID')

    args = parser.parse_args()

    db = ResearchArticleDB()
    analyzer = ArticleAnalyzer()

    try:
        if args.command == 'add':
            if not args.title:
                print("Error: Title is required for adding articles")
                return

            article_data = {
                'title': args.title,
                'authors': args.authors or '',
                'journal': args.journal or '',
                'year': args.year or datetime.now().year,
                'category': args.category or 'general',
                'file_path': args.file or '',
                'full_text': args.text or ''
            }

            # Analyze the article
            if args.text:
                analysis = analyzer.analyze_text(args.text)
                article_data['keywords'] = ', '.join([kw for kws in analysis['keywords_found'].values() for kw in kws])
                article_data['methodology'] = ', '.join(analysis['methodology_indicators'])

                # Auto-categorize if not provided
                if args.category == 'general' and analysis['categories']:
                    article_data['category'] = analysis['categories'][0]

            article_id = db.add_article(article_data)
            print(f"Article added with ID: {article_id}")

            # Extract and add evidence
            if args.text:
                evidence_list = analyzer.extract_evidence(args.text, article_id)
                for evidence in evidence_list:
                    db.add_evidence(article_id, evidence)
                print(f"Extracted {len(evidence_list)} evidence items")

        elif args.command == 'search':
            results = db.search_articles(
                query=args.query or '',
                category=args.category or ''
            )

            print(f"Found {len(results)} articles:")
            for article in results:
                print(f"\nID: {article['id']}")
                print(f"Title: {article['title']}")
                print(f"Authors: {article['authors']}")
                print(f"Year: {article['year']}")
                print(f"Category: {article['category']}")
                print(f"Relevance Score: {article['relevance_score']}")

        elif args.command == 'evidence':
            if args.category:
                evidence = db.get_evidence_by_category(args.category)
                print(f"Evidence for category '{args.category}':")
                for item in evidence:
                    print(f"\nFrom: {item['title']} ({item['year']})")
                    print(f"Content: {item['content'][:200]}...")
                    print(f"Strength: {item['strength']}")
            else:
                print("Please specify a category with --category")

        elif args.command == 'summary':
            if args.id:
                summary = db.get_article_summary(args.id)
                print(f"Article Summary for ID {args.id}:")
                print(f"Title: {summary['title']}")
                print(f"Authors: {summary['authors']}")
                print(f"Evidence items: {len(summary['evidence'])}")
                for evidence in summary['evidence']:
                    print(f"  - {evidence['relevance_category']}: {evidence['content'][:100]}...")
            else:
                print("Please specify an article ID with --id")

        elif args.command == 'analyze':
            if args.text:
                analysis = analyzer.analyze_text(args.text)
                print("Analysis Results:")
                print(f"Categories: {', '.join(analysis['categories'])}")
                print(f"Methodologies: {', '.join(analysis['methodology_indicators'])}")
                print(f"Outcome measures: {', '.join(analysis['outcome_measures'])}")
                for category, keywords in analysis['keywords_found'].items():
                    print(f"{category}: {', '.join(keywords)}")
            else:
                print("Please provide text to analyze with --text")

    finally:
        db.close()

if __name__ == "__main__":
    main()