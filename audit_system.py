#!/usr/bin/env python3
"""
Quality Improvement Project - Audit and Validation System
Comprehensive auditing system to ensure data integrity, minimize misinformation,
and track all system operations for academic accountability
"""

import sqlite3
import json
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import re
import difflib

class AuditEventType(Enum):
    ARTICLE_ADDED = "article_added"
    ARTICLE_MODIFIED = "article_modified"
    EVIDENCE_EXTRACTED = "evidence_extracted"
    EVIDENCE_MODIFIED = "evidence_modified"
    ANALYSIS_PERFORMED = "analysis_performed"
    SEARCH_PERFORMED = "search_performed"
    REPORT_GENERATED = "report_generated"
    DATA_EXPORTED = "data_exported"
    MANUAL_REVIEW = "manual_review"
    BIAS_FLAGGED = "bias_flagged"
    ERROR_CORRECTED = "error_corrected"

class ConfidenceLevel(Enum):
    VERY_HIGH = "very_high"    # 90-100% - Direct quotes, clear methodology
    HIGH = "high"              # 75-89% - Clear statements, good context
    MEDIUM = "medium"          # 50-74% - Reasonable inference, some uncertainty
    LOW = "low"                # 25-49% - Weak inference, limited context
    VERY_LOW = "very_low"      # 0-24% - Speculative, poor context

@dataclass
class AuditEvent:
    event_type: AuditEventType
    timestamp: datetime
    user_action: str
    data_before: Optional[str]
    data_after: Optional[str]
    confidence_score: Optional[float]
    validation_flags: List[str]
    source_reference: Optional[str]
    notes: Optional[str]

class AuditTrail:
    def __init__(self, db_path: str = "research_articles.db"):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self.init_audit_tables()

    def init_audit_tables(self):
        """Initialize audit and validation tables"""
        cursor = self.conn.cursor()

        # Audit trail table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_trail (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            user_action TEXT NOT NULL,
            affected_table TEXT,
            affected_record_id INTEGER,
            data_before TEXT,
            data_after TEXT,
            confidence_score REAL,
            validation_flags TEXT,
            source_reference TEXT,
            notes TEXT,
            session_id TEXT,
            data_hash TEXT
        )
        """)

        # Source verification table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS source_verification (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article_id INTEGER,
            original_source TEXT,
            verification_status TEXT,
            doi_verified BOOLEAN DEFAULT FALSE,
            citation_format TEXT,
            access_date TIMESTAMP,
            verification_notes TEXT,
            FOREIGN KEY (article_id) REFERENCES articles (id)
        )
        """)

        # Bias detection flags
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS bias_flags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article_id INTEGER,
            evidence_id INTEGER,
            bias_type TEXT,
            confidence_level TEXT,
            flag_reason TEXT,
            auto_detected BOOLEAN DEFAULT TRUE,
            human_reviewed BOOLEAN DEFAULT FALSE,
            reviewer_notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (article_id) REFERENCES articles (id),
            FOREIGN KEY (evidence_id) REFERENCES evidence (id)
        )
        """)

        # Data integrity checks
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS integrity_checks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            check_type TEXT NOT NULL,
            target_table TEXT,
            target_record_id INTEGER,
            check_result TEXT,
            issues_found TEXT,
            severity_level TEXT,
            auto_fixed BOOLEAN DEFAULT FALSE,
            check_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

        # Manual review queue
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS review_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_type TEXT NOT NULL,
            item_id INTEGER,
            priority_level TEXT,
            review_reason TEXT,
            status TEXT DEFAULT 'pending',
            assigned_reviewer TEXT,
            review_notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            reviewed_at TIMESTAMP,
            resolution TEXT
        )
        """)

        # Evidence confidence tracking
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS evidence_confidence (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            evidence_id INTEGER,
            confidence_level TEXT,
            confidence_score REAL,
            extraction_method TEXT,
            context_quality REAL,
            source_reliability REAL,
            bias_indicators TEXT,
            manual_override BOOLEAN DEFAULT FALSE,
            override_reason TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (evidence_id) REFERENCES evidence (id)
        )
        """)

        self.conn.commit()

    def log_event(self, event: AuditEvent, affected_table: str = None, affected_record_id: int = None):
        """Log an audit event"""
        cursor = self.conn.cursor()

        session_id = self._get_session_id()
        data_hash = None

        if event.data_after:
            data_hash = hashlib.sha256(event.data_after.encode()).hexdigest()

        cursor.execute("""
        INSERT INTO audit_trail
        (event_type, user_action, affected_table, affected_record_id,
         data_before, data_after, confidence_score, validation_flags,
         source_reference, notes, session_id, data_hash)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            event.event_type.value,
            event.user_action,
            affected_table,
            affected_record_id,
            event.data_before,
            event.data_after,
            event.confidence_score,
            json.dumps(event.validation_flags) if event.validation_flags else None,
            event.source_reference,
            event.notes,
            session_id,
            data_hash
        ))

        self.conn.commit()
        return cursor.lastrowid

    def _get_session_id(self) -> str:
        """Generate or retrieve session ID for tracking related operations"""
        # Simple session ID based on current time - in production, this would be more sophisticated
        return datetime.now().strftime('%Y%m%d_%H%M%S')

class BiasDetector:
    """Detect potential bias in research articles and extracted evidence"""

    BIAS_INDICATORS = {
        "language_bias": [
            # Absolute language that may indicate bias
            "always", "never", "all patients", "no patients", "completely", "totally",
            "obviously", "clearly shows", "proves beyond doubt", "undeniable"
        ],
        "selection_bias": [
            "cherry-picked", "selected cases", "convenient sample", "non-random",
            "hand-picked", "author's choice", "subjective selection"
        ],
        "confirmation_bias": [
            "confirms our hypothesis", "as expected", "predictably", "not surprisingly",
            "validates our assumption", "supports our belief"
        ],
        "commercial_bias": [
            "sponsored by", "funded by pharmaceutical", "industry support",
            "company provided", "manufacturer supplied", "financial interest"
        ],
        "publication_bias": [
            "preliminary results", "pilot study only", "limited sample",
            "inconclusive", "requires further research", "trend suggests"
        ]
    }

    METHODOLOGICAL_RED_FLAGS = [
        "small sample size", "convenience sample", "no control group",
        "retrospective only", "single center", "non-blinded",
        "self-reported", "voluntary response", "no randomization"
    ]

    def detect_bias(self, text: str, source_info: Dict) -> List[Dict]:
        """Detect potential bias in text content"""
        text_lower = text.lower()
        bias_flags = []

        # Check for language bias
        for bias_type, indicators in self.BIAS_INDICATORS.items():
            found_indicators = [ind for ind in indicators if ind in text_lower]
            if found_indicators:
                confidence = min(len(found_indicators) * 0.2, 1.0)  # Scale to 0-1
                bias_flags.append({
                    "bias_type": bias_type,
                    "confidence_level": self._get_confidence_level(confidence),
                    "flag_reason": f"Found indicators: {', '.join(found_indicators)}",
                    "indicators": found_indicators
                })

        # Check for methodological issues
        method_issues = [flag for flag in self.METHODOLOGICAL_RED_FLAGS if flag in text_lower]
        if method_issues:
            confidence = min(len(method_issues) * 0.3, 1.0)
            bias_flags.append({
                "bias_type": "methodological_weakness",
                "confidence_level": self._get_confidence_level(confidence),
                "flag_reason": f"Methodological concerns: {', '.join(method_issues)}",
                "indicators": method_issues
            })

        # Check source credibility
        if source_info:
            source_flags = self._check_source_credibility(source_info)
            bias_flags.extend(source_flags)

        return bias_flags

    def _get_confidence_level(self, score: float) -> str:
        """Convert numeric confidence to level"""
        if score >= 0.9: return ConfidenceLevel.VERY_HIGH.value
        elif score >= 0.75: return ConfidenceLevel.HIGH.value
        elif score >= 0.5: return ConfidenceLevel.MEDIUM.value
        elif score >= 0.25: return ConfidenceLevel.LOW.value
        else: return ConfidenceLevel.VERY_LOW.value

    def _check_source_credibility(self, source_info: Dict) -> List[Dict]:
        """Check source credibility indicators"""
        flags = []

        # Check for predatory journal indicators
        if source_info.get('journal'):
            journal = source_info['journal'].lower()
            predatory_indicators = ["international journal of", "global journal", "world journal"]
            if any(indicator in journal for indicator in predatory_indicators):
                flags.append({
                    "bias_type": "source_credibility",
                    "confidence_level": ConfidenceLevel.MEDIUM.value,
                    "flag_reason": "Potential predatory journal pattern detected",
                    "indicators": [journal]
                })

        # Check for missing DOI
        if not source_info.get('doi'):
            flags.append({
                "bias_type": "source_verification",
                "confidence_level": ConfidenceLevel.LOW.value,
                "flag_reason": "No DOI provided - difficult to verify source",
                "indicators": ["missing_doi"]
            })

        return flags

class DataIntegrityValidator:
    """Validate data integrity and consistency"""

    def __init__(self, db_connection):
        self.conn = db_connection

    def validate_article_data(self, article_id: int) -> List[Dict]:
        """Validate article data integrity"""
        cursor = self.conn.cursor()
        issues = []

        # Get article data
        cursor.execute("SELECT * FROM articles WHERE id = ?", (article_id,))
        article = cursor.fetchone()

        if not article:
            return [{"issue": "Article not found", "severity": "critical"}]

        # Check required fields
        required_fields = ['title', 'authors', 'year']
        for field in required_fields:
            if not article[field]:
                issues.append({
                    "issue": f"Missing {field}",
                    "severity": "high",
                    "recommendation": f"Please provide {field} for complete citation"
                })

        # Validate year
        current_year = datetime.now().year
        if article['year']:
            if article['year'] > current_year:
                issues.append({
                    "issue": "Future publication date",
                    "severity": "high",
                    "recommendation": "Verify publication year"
                })
            if article['year'] < 1950:
                issues.append({
                    "issue": "Very old publication",
                    "severity": "medium",
                    "recommendation": "Consider currency of research"
                })

        # Check for QI project relevance (within 5 years)
        if article['year'] and article['year'] < (current_year - 5):
            issues.append({
                "issue": "Article older than 5 years",
                "severity": "medium",
                "recommendation": "QI project requires recent evidence (within 5 years)"
            })

        # Validate text content quality
        if article['full_text']:
            text_issues = self._validate_text_quality(article['full_text'])
            issues.extend(text_issues)

        return issues

    def _validate_text_quality(self, text: str) -> List[Dict]:
        """Validate quality of extracted text"""
        issues = []

        # Check for OCR errors (common patterns)
        ocr_patterns = [
            r'\b[a-z]{1}[A-Z]{1}[a-z]+',  # Mixed case within words
            r'\d+[a-z]+\d+',  # Numbers mixed with letters
            r'[^\w\s]{3,}',   # Multiple special characters
        ]

        for pattern in ocr_patterns:
            matches = re.findall(pattern, text)
            if len(matches) > 10:  # Threshold for suspicion
                issues.append({
                    "issue": "Possible OCR errors detected",
                    "severity": "medium",
                    "recommendation": "Review text for scanning/OCR errors",
                    "examples": matches[:5]
                })

        # Check text length
        if len(text.split()) < 100:
            issues.append({
                "issue": "Very short text content",
                "severity": "medium",
                "recommendation": "Ensure complete article content is captured"
            })

        return issues

    def validate_evidence_extraction(self, evidence_id: int) -> List[Dict]:
        """Validate evidence extraction quality"""
        cursor = self.conn.cursor()
        issues = []

        cursor.execute("SELECT * FROM evidence WHERE id = ?", (evidence_id,))
        evidence = cursor.fetchone()

        if not evidence:
            return [{"issue": "Evidence not found", "severity": "critical"}]

        # Check content quality
        if not evidence['content'] or len(evidence['content'].strip()) < 20:
            issues.append({
                "issue": "Evidence content too short",
                "severity": "high",
                "recommendation": "Provide more substantial evidence excerpt"
            })

        # Check for missing context
        if not evidence['page_reference']:
            issues.append({
                "issue": "Missing source reference",
                "severity": "medium",
                "recommendation": "Provide page number or section reference"
            })

        return issues

class ConfidenceScorer:
    """Calculate confidence scores for extracted evidence"""

    def calculate_confidence(self, evidence_content: str, article_context: Dict,
                           extraction_method: str = "automated") -> Dict:
        """Calculate confidence score for evidence"""

        scores = {
            "context_quality": self._score_context_quality(evidence_content),
            "source_reliability": self._score_source_reliability(article_context),
            "extraction_quality": self._score_extraction_quality(evidence_content, extraction_method),
            "specificity": self._score_specificity(evidence_content)
        }

        # Calculate weighted overall confidence
        weights = {
            "context_quality": 0.3,
            "source_reliability": 0.25,
            "extraction_quality": 0.25,
            "specificity": 0.2
        }

        overall_score = sum(score * weights[category] for category, score in scores.items())
        confidence_level = self._score_to_confidence_level(overall_score)

        return {
            "overall_score": round(overall_score, 3),
            "confidence_level": confidence_level,
            "component_scores": scores,
            "recommendations": self._generate_confidence_recommendations(scores)
        }

    def _score_context_quality(self, content: str) -> float:
        """Score the quality of context around extracted evidence"""
        score = 0.5  # Base score

        # Length bonus
        word_count = len(content.split())
        if word_count >= 100: score += 0.2
        elif word_count >= 50: score += 0.1

        # Completeness indicators
        completeness_indicators = ["conclusion", "results", "findings", "demonstrated", "showed"]
        if any(indicator in content.lower() for indicator in completeness_indicators):
            score += 0.1

        # Quantitative data presence
        numbers_pattern = r'\d+\.?\d*\s*%|\d+\s*patients|\d+\s*cases|p\s*[<>=]\s*\d+\.\d+'
        if re.search(numbers_pattern, content, re.IGNORECASE):
            score += 0.2

        return min(score, 1.0)

    def _score_source_reliability(self, article_context: Dict) -> float:
        """Score reliability of the source article"""
        score = 0.5  # Base score

        # Publication recency
        year = article_context.get('year')
        if year:
            years_old = datetime.now().year - year
            if years_old <= 2: score += 0.3
            elif years_old <= 5: score += 0.1

        # DOI presence
        if article_context.get('doi'):
            score += 0.2

        return min(score, 1.0)

    def _score_extraction_quality(self, content: str, method: str) -> float:
        """Score the quality of extraction method"""
        score = 0.5

        if method == "manual":
            score += 0.3
        elif method == "automated_verified":
            score += 0.2

        # Check for truncation indicators
        if content.endswith("...") or content.startswith("..."):
            score -= 0.1

        return max(min(score, 1.0), 0.0)

    def _score_specificity(self, content: str) -> float:
        """Score how specific and actionable the evidence is"""
        score = 0.5

        # Specific methodology mentions
        specific_terms = ["randomized", "controlled", "systematic", "meta-analysis",
                         "statistical", "significant", "intervention"]
        found_terms = sum(1 for term in specific_terms if term in content.lower())
        score += min(found_terms * 0.1, 0.3)

        # Vague language penalty
        vague_terms = ["may", "might", "possibly", "perhaps", "seems", "appears"]
        vague_count = sum(1 for term in vague_terms if term in content.lower())
        score -= min(vague_count * 0.05, 0.2)

        return max(min(score, 1.0), 0.0)

    def _score_to_confidence_level(self, score: float) -> str:
        """Convert numeric score to confidence level"""
        if score >= 0.9: return ConfidenceLevel.VERY_HIGH.value
        elif score >= 0.75: return ConfidenceLevel.HIGH.value
        elif score >= 0.5: return ConfidenceLevel.MEDIUM.value
        elif score >= 0.25: return ConfidenceLevel.LOW.value
        else: return ConfidenceLevel.VERY_LOW.value

    def _generate_confidence_recommendations(self, scores: Dict) -> List[str]:
        """Generate recommendations to improve confidence"""
        recommendations = []

        if scores["context_quality"] < 0.5:
            recommendations.append("Include more context around the evidence")
        if scores["source_reliability"] < 0.5:
            recommendations.append("Verify source credibility and add DOI if available")
        if scores["extraction_quality"] < 0.5:
            recommendations.append("Consider manual review of automated extraction")
        if scores["specificity"] < 0.5:
            recommendations.append("Look for more specific, quantitative evidence")

        return recommendations

class AuditManager:
    """Main audit management system"""

    def __init__(self, db_path: str = "research_articles.db"):
        self.audit_trail = AuditTrail(db_path)
        self.bias_detector = BiasDetector()
        self.integrity_validator = DataIntegrityValidator(self.audit_trail.conn)
        self.confidence_scorer = ConfidenceScorer()

    def audit_article_addition(self, article_id: int, article_data: Dict) -> Dict:
        """Comprehensive audit of newly added article"""
        audit_results = {
            "article_id": article_id,
            "integrity_issues": [],
            "bias_flags": [],
            "confidence_assessment": {},
            "recommendations": []
        }

        # Log the addition
        event = AuditEvent(
            event_type=AuditEventType.ARTICLE_ADDED,
            timestamp=datetime.now(),
            user_action="Article added to database",
            data_before=None,
            data_after=json.dumps(article_data),
            confidence_score=None,
            validation_flags=[],
            source_reference=article_data.get('doi') or article_data.get('url'),
            notes=f"Article: {article_data.get('title', 'Unknown')}"
        )
        self.audit_trail.log_event(event, "articles", article_id)

        # Validate data integrity
        audit_results["integrity_issues"] = self.integrity_validator.validate_article_data(article_id)

        # Detect bias
        if article_data.get('full_text'):
            bias_flags = self.bias_detector.detect_bias(
                article_data['full_text'],
                article_data
            )
            audit_results["bias_flags"] = bias_flags

            # Store bias flags in database
            for flag in bias_flags:
                self._store_bias_flag(article_id, None, flag)

        # Generate recommendations
        audit_results["recommendations"] = self._generate_audit_recommendations(audit_results)

        return audit_results

    def audit_evidence_extraction(self, evidence_id: int, evidence_data: Dict,
                                 article_context: Dict) -> Dict:
        """Audit evidence extraction process"""

        # Calculate confidence
        confidence_assessment = self.confidence_scorer.calculate_confidence(
            evidence_data['content'],
            article_context
        )

        # Store confidence data
        self._store_confidence_data(evidence_id, confidence_assessment)

        # Validate extraction
        integrity_issues = self.integrity_validator.validate_evidence_extraction(evidence_id)

        # Detect bias in evidence
        bias_flags = self.bias_detector.detect_bias(evidence_data['content'], article_context)
        for flag in bias_flags:
            self._store_bias_flag(article_context.get('id'), evidence_id, flag)

        # Log the extraction
        event = AuditEvent(
            event_type=AuditEventType.EVIDENCE_EXTRACTED,
            timestamp=datetime.now(),
            user_action="Evidence extracted from article",
            data_before=None,
            data_after=json.dumps(evidence_data),
            confidence_score=confidence_assessment["overall_score"],
            validation_flags=[issue["issue"] for issue in integrity_issues],
            source_reference=evidence_data.get('page_reference'),
            notes=f"Confidence: {confidence_assessment['confidence_level']}"
        )
        self.audit_trail.log_event(event, "evidence", evidence_id)

        return {
            "evidence_id": evidence_id,
            "confidence_assessment": confidence_assessment,
            "integrity_issues": integrity_issues,
            "bias_flags": bias_flags
        }

    def _store_bias_flag(self, article_id: int, evidence_id: int, bias_flag: Dict):
        """Store bias flag in database"""
        cursor = self.audit_trail.conn.cursor()
        cursor.execute("""
        INSERT INTO bias_flags
        (article_id, evidence_id, bias_type, confidence_level, flag_reason)
        VALUES (?, ?, ?, ?, ?)
        """, (
            article_id,
            evidence_id,
            bias_flag['bias_type'],
            bias_flag['confidence_level'],
            bias_flag['flag_reason']
        ))
        self.audit_trail.conn.commit()

    def _store_confidence_data(self, evidence_id: int, confidence_data: Dict):
        """Store confidence assessment in database"""
        cursor = self.audit_trail.conn.cursor()
        cursor.execute("""
        INSERT INTO evidence_confidence
        (evidence_id, confidence_level, confidence_score, context_quality,
         source_reliability, bias_indicators)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            evidence_id,
            confidence_data['confidence_level'],
            confidence_data['overall_score'],
            confidence_data['component_scores']['context_quality'],
            confidence_data['component_scores']['source_reliability'],
            json.dumps(confidence_data.get('bias_indicators', []))
        ))
        self.audit_trail.conn.commit()

    def _generate_audit_recommendations(self, audit_results: Dict) -> List[str]:
        """Generate actionable recommendations based on audit results"""
        recommendations = []

        # High-severity integrity issues
        high_issues = [issue for issue in audit_results["integrity_issues"]
                      if issue.get("severity") == "high"]
        if high_issues:
            recommendations.append("🔴 Address high-severity data issues before using this article")

        # Bias concerns
        high_bias = [flag for flag in audit_results["bias_flags"]
                    if flag["confidence_level"] in ["high", "very_high"]]
        if high_bias:
            recommendations.append("⚠️ High bias risk detected - manual review recommended")

        # Missing information
        if any("Missing" in issue["issue"] for issue in audit_results["integrity_issues"]):
            recommendations.append("📝 Complete missing citation information")

        return recommendations

    def generate_audit_report(self, article_id: int = None) -> str:
        """Generate comprehensive audit report"""
        cursor = self.audit_trail.conn.cursor()

        report = []
        report.append("RESEARCH INTEGRITY AUDIT REPORT")
        report.append("=" * 50)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        if article_id:
            # Single article audit
            report.extend(self._generate_single_article_audit(article_id))
        else:
            # Full database audit
            report.extend(self._generate_full_database_audit())

        return "\n".join(report)

    def _generate_single_article_audit(self, article_id: int) -> List[str]:
        """Generate audit report for single article"""
        cursor = self.audit_trail.conn.cursor()
        report = []

        # Get article info
        cursor.execute("SELECT * FROM articles WHERE id = ?", (article_id,))
        article = cursor.fetchone()

        if not article:
            return ["Article not found"]

        report.append(f"ARTICLE AUDIT: {article['title']}")
        report.append("-" * 40)

        # Integrity issues
        cursor.execute("""
        SELECT * FROM integrity_checks
        WHERE target_table = 'articles' AND target_record_id = ?
        ORDER BY severity_level DESC
        """, (article_id,))

        issues = cursor.fetchall()
        if issues:
            report.append("\nINTEGRITY ISSUES:")
            for issue in issues:
                report.append(f"  {issue['severity_level'].upper()}: {issue['issues_found']}")

        # Bias flags
        cursor.execute("SELECT * FROM bias_flags WHERE article_id = ?", (article_id,))
        bias_flags = cursor.fetchall()

        if bias_flags:
            report.append("\nBIAS INDICATORS:")
            for flag in bias_flags:
                report.append(f"  {flag['bias_type']}: {flag['flag_reason']}")

        # Evidence confidence
        cursor.execute("""
        SELECT ec.*, e.content
        FROM evidence_confidence ec
        JOIN evidence e ON ec.evidence_id = e.id
        WHERE e.article_id = ?
        """, (article_id,))

        confidence_data = cursor.fetchall()
        if confidence_data:
            report.append("\nEVIDENCE CONFIDENCE:")
            for item in confidence_data:
                report.append(f"  {item['confidence_level']}: {item['content'][:100]}...")

        return report

    def _generate_full_database_audit(self) -> List[str]:
        """Generate audit report for entire database"""
        cursor = self.audit_trail.conn.cursor()
        report = []

        # Summary statistics
        cursor.execute("SELECT COUNT(*) FROM articles")
        total_articles = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM evidence")
        total_evidence = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM bias_flags")
        total_bias_flags = cursor.fetchone()[0]

        report.append("DATABASE SUMMARY:")
        report.append(f"  Total Articles: {total_articles}")
        report.append(f"  Total Evidence Items: {total_evidence}")
        report.append(f"  Total Bias Flags: {total_bias_flags}")
        report.append("")

        # High-priority issues
        cursor.execute("""
        SELECT COUNT(*) FROM integrity_checks
        WHERE severity_level = 'high' OR severity_level = 'critical'
        """)
        high_issues = cursor.fetchone()[0]

        if high_issues > 0:
            report.append(f"⚠️  HIGH PRIORITY: {high_issues} critical/high severity issues need attention")
            report.append("")

        # Confidence distribution
        cursor.execute("""
        SELECT confidence_level, COUNT(*)
        FROM evidence_confidence
        GROUP BY confidence_level
        """)
        confidence_dist = cursor.fetchall()

        if confidence_dist:
            report.append("EVIDENCE CONFIDENCE DISTRIBUTION:")
            for level, count in confidence_dist:
                report.append(f"  {level}: {count} items")

        return report

    def close(self):
        """Close audit system"""
        self.audit_trail.conn.close()


def main():
    """Command line interface for audit system"""
    import argparse

    parser = argparse.ArgumentParser(description='Research Integrity Audit System')
    parser.add_argument('--audit-article', type=int, help='Audit specific article by ID')
    parser.add_argument('--full-audit', action='store_true', help='Run full database audit')
    parser.add_argument('--save-report', action='store_true', help='Save audit report to file')

    args = parser.parse_args()

    audit_manager = AuditManager()

    try:
        if args.audit_article:
            report = audit_manager.generate_audit_report(args.audit_article)
        else:
            report = audit_manager.generate_audit_report()

        print(report)

        if args.save_report:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"audit_report_{timestamp}.txt"
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"\nAudit report saved to: {filename}")

    finally:
        audit_manager.close()


if __name__ == "__main__":
    main()