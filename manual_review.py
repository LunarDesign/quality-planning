#!/usr/bin/env python3
"""
Quality Improvement Project - Manual Review System
Interface for human review and correction of automated analysis
"""

import sqlite3
import json
from datetime import datetime
from typing import Dict, List, Optional
from research_manager import ResearchArticleDB
from audit_system import AuditManager, AuditEventType, AuditEvent

class ManualReviewSystem:
    """System for manual review and correction of automated analysis"""

    def __init__(self, db_path: str = "research_articles.db"):
        self.db = ResearchArticleDB(db_path)
        self.audit_manager = AuditManager(db_path)
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row

    def get_review_queue(self, priority: str = None) -> List[Dict]:
        """Get items requiring manual review"""
        cursor = self.conn.cursor()

        sql = "SELECT * FROM review_queue WHERE status = 'pending'"
        params = []

        if priority:
            sql += " AND priority_level = ?"
            params.append(priority)

        sql += " ORDER BY priority_level, created_at"

        cursor.execute(sql, params)
        return [dict(row) for row in cursor.fetchall()]

    def get_high_bias_items(self) -> List[Dict]:
        """Get items with high bias indicators requiring review"""
        cursor = self.conn.cursor()

        cursor.execute("""
        SELECT bf.*, a.title, e.content
        FROM bias_flags bf
        LEFT JOIN articles a ON bf.article_id = a.id
        LEFT JOIN evidence e ON bf.evidence_id = e.id
        WHERE bf.confidence_level IN ('high', 'very_high')
        AND bf.human_reviewed = FALSE
        ORDER BY bf.confidence_level DESC, bf.created_at
        """)

        return [dict(row) for row in cursor.fetchall()]

    def get_low_confidence_evidence(self, threshold: float = 0.5) -> List[Dict]:
        """Get evidence with low confidence scores requiring review"""
        cursor = self.conn.cursor()

        cursor.execute("""
        SELECT ec.*, e.content, a.title
        FROM evidence_confidence ec
        JOIN evidence e ON ec.evidence_id = e.id
        JOIN articles a ON e.article_id = a.id
        WHERE ec.confidence_score < ? AND ec.manual_override = FALSE
        ORDER BY ec.confidence_score ASC
        """, (threshold,))

        return [dict(row) for row in cursor.fetchall()]

    def review_article(self, article_id: int) -> Dict:
        """Interactive review of an article"""
        print(f"\n--- REVIEWING ARTICLE ID: {article_id} ---")

        # Get article data
        article = self.db.get_article_summary(article_id)
        if not article:
            return {"error": "Article not found"}

        print(f"Title: {article['title']}")
        print(f"Authors: {article['authors']}")
        print(f"Year: {article['year']}")
        print(f"Journal: {article['journal']}")

        # Show integrity issues
        integrity_issues = self.audit_manager.integrity_validator.validate_article_data(article_id)
        if integrity_issues:
            print(f"\n🔍 INTEGRITY ISSUES FOUND ({len(integrity_issues)}):")
            for i, issue in enumerate(integrity_issues, 1):
                print(f"{i}. {issue['severity'].upper()}: {issue['issue']}")
                if 'recommendation' in issue:
                    print(f"   Recommendation: {issue['recommendation']}")

        # Show bias flags
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM bias_flags WHERE article_id = ?", (article_id,))
        bias_flags = cursor.fetchall()

        if bias_flags:
            print(f"\n⚠️  BIAS INDICATORS FOUND ({len(bias_flags)}):")
            for i, flag in enumerate(bias_flags, 1):
                print(f"{i}. {flag['bias_type']} ({flag['confidence_level']})")
                print(f"   Reason: {flag['flag_reason']}")

        # Interactive review menu
        review_results = self._interactive_article_review(article_id, integrity_issues, bias_flags)

        # Log the review
        event = AuditEvent(
            event_type=AuditEventType.MANUAL_REVIEW,
            timestamp=datetime.now(),
            user_action="Manual article review completed",
            data_before=None,
            data_after=json.dumps(review_results),
            confidence_score=None,
            validation_flags=[],
            source_reference=f"Article ID: {article_id}",
            notes="Human review and corrections applied"
        )
        self.audit_manager.audit_trail.log_event(event, "articles", article_id)

        return review_results

    def _interactive_article_review(self, article_id: int, integrity_issues: List, bias_flags: List) -> Dict:
        """Interactive review process for article"""
        corrections = {
            "integrity_fixes": [],
            "bias_assessments": [],
            "confidence_overrides": [],
            "notes": []
        }

        print("\n--- REVIEW ACTIONS ---")
        print("1. Fix integrity issues")
        print("2. Review bias flags")
        print("3. Override confidence scores")
        print("4. Add review notes")
        print("5. Complete review")

        while True:
            choice = input("\nSelect action (1-5): ").strip()

            if choice == "1":
                corrections["integrity_fixes"].extend(self._fix_integrity_issues(article_id, integrity_issues))
            elif choice == "2":
                corrections["bias_assessments"].extend(self._review_bias_flags(article_id, bias_flags))
            elif choice == "3":
                corrections["confidence_overrides"].extend(self._override_confidence_scores(article_id))
            elif choice == "4":
                note = input("Enter review note: ").strip()
                if note:
                    corrections["notes"].append({
                        "timestamp": datetime.now().isoformat(),
                        "note": note
                    })
            elif choice == "5":
                break
            else:
                print("Invalid choice. Please select 1-5.")

        return corrections

    def _fix_integrity_issues(self, article_id: int, issues: List) -> List[Dict]:
        """Fix integrity issues interactively"""
        fixes = []

        print(f"\n--- FIXING INTEGRITY ISSUES ---")
        for i, issue in enumerate(issues, 1):
            print(f"\n{i}. {issue['severity'].upper()}: {issue['issue']}")
            if 'recommendation' in issue:
                print(f"   Recommendation: {issue['recommendation']}")

            action = input("Fix this issue? (y/n/s=skip all): ").strip().lower()

            if action == 's':
                break
            elif action == 'y':
                fix_result = self._apply_integrity_fix(article_id, issue)
                if fix_result:
                    fixes.append(fix_result)

        return fixes

    def _apply_integrity_fix(self, article_id: int, issue: Dict) -> Optional[Dict]:
        """Apply a specific integrity fix"""
        cursor = self.conn.cursor()

        if "Missing" in issue['issue']:
            field_name = issue['issue'].replace("Missing ", "").lower()
            new_value = input(f"Enter {field_name}: ").strip()

            if new_value:
                cursor.execute(f"UPDATE articles SET {field_name} = ? WHERE id = ?",
                             (new_value, article_id))
                self.conn.commit()

                return {
                    "issue": issue['issue'],
                    "fix_applied": f"Updated {field_name} to '{new_value}'",
                    "timestamp": datetime.now().isoformat()
                }

        elif "Future publication date" in issue['issue']:
            new_year = input("Enter correct publication year: ").strip()
            try:
                year = int(new_year)
                cursor.execute("UPDATE articles SET year = ? WHERE id = ?", (year, article_id))
                self.conn.commit()

                return {
                    "issue": issue['issue'],
                    "fix_applied": f"Updated year to {year}",
                    "timestamp": datetime.now().isoformat()
                }
            except ValueError:
                print("Invalid year entered.")

        return None

    def _review_bias_flags(self, article_id: int, bias_flags: List) -> List[Dict]:
        """Review bias flags interactively"""
        assessments = []

        print(f"\n--- REVIEWING BIAS FLAGS ---")
        for i, flag in enumerate(bias_flags, 1):
            print(f"\n{i}. {flag['bias_type'].upper()} ({flag['confidence_level']})")
            print(f"   Reason: {flag['flag_reason']}")

            print("   Assessment options:")
            print("   1. Confirm bias (flag is valid)")
            print("   2. Dismiss bias (false positive)")
            print("   3. Needs more review")
            print("   4. Skip")

            choice = input("   Your assessment (1-4): ").strip()

            assessment = None
            if choice == "1":
                assessment = "confirmed"
                notes = input("   Additional notes (optional): ").strip()
            elif choice == "2":
                assessment = "dismissed"
                notes = input("   Reason for dismissal: ").strip()
            elif choice == "3":
                assessment = "needs_review"
                notes = input("   Review notes: ").strip()
            elif choice == "4":
                continue

            if assessment:
                # Update bias flag
                cursor = self.conn.cursor()
                cursor.execute("""
                UPDATE bias_flags
                SET human_reviewed = TRUE, reviewer_notes = ?
                WHERE id = ?
                """, (notes, flag['id']))
                self.conn.commit()

                assessments.append({
                    "bias_flag_id": flag['id'],
                    "bias_type": flag['bias_type'],
                    "assessment": assessment,
                    "notes": notes,
                    "timestamp": datetime.now().isoformat()
                })

        return assessments

    def _override_confidence_scores(self, article_id: int) -> List[Dict]:
        """Override confidence scores for evidence"""
        overrides = []

        # Get evidence for this article
        cursor = self.conn.cursor()
        cursor.execute("""
        SELECT e.*, ec.confidence_level, ec.confidence_score
        FROM evidence e
        LEFT JOIN evidence_confidence ec ON e.id = ec.evidence_id
        WHERE e.article_id = ?
        """, (article_id,))

        evidence_items = cursor.fetchall()

        if not evidence_items:
            print("No evidence items found for this article.")
            return overrides

        print(f"\n--- CONFIDENCE SCORE OVERRIDES ---")
        print(f"Found {len(evidence_items)} evidence items.")

        for i, item in enumerate(evidence_items, 1):
            current_level = item['confidence_level'] or 'not_set'
            current_score = item['confidence_score'] or 0

            print(f"\n{i}. Evidence: {item['content'][:100]}...")
            print(f"   Current confidence: {current_level} ({current_score:.2f})")

            override = input("   Override confidence? (y/n): ").strip().lower()
            if override == 'y':
                print("   Confidence levels: very_low, low, medium, high, very_high")
                new_level = input("   New confidence level: ").strip().lower()

                if new_level in ['very_low', 'low', 'medium', 'high', 'very_high']:
                    # Map level to score
                    level_scores = {
                        'very_low': 0.2, 'low': 0.4, 'medium': 0.6,
                        'high': 0.8, 'very_high': 0.95
                    }
                    new_score = level_scores[new_level]

                    reason = input("   Reason for override: ").strip()

                    # Update confidence
                    cursor.execute("""
                    UPDATE evidence_confidence
                    SET confidence_level = ?, confidence_score = ?,
                        manual_override = TRUE, override_reason = ?
                    WHERE evidence_id = ?
                    """, (new_level, new_score, reason, item['id']))
                    self.conn.commit()

                    overrides.append({
                        "evidence_id": item['id'],
                        "old_level": current_level,
                        "new_level": new_level,
                        "old_score": current_score,
                        "new_score": new_score,
                        "reason": reason,
                        "timestamp": datetime.now().isoformat()
                    })

        return overrides

    def generate_review_report(self) -> str:
        """Generate summary report of manual review activities"""
        cursor = self.conn.cursor()

        report = []
        report.append("MANUAL REVIEW SUMMARY REPORT")
        report.append("=" * 40)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        # Review queue status
        cursor.execute("""
        SELECT status, COUNT(*) as count
        FROM review_queue
        GROUP BY status
        """)
        queue_stats = cursor.fetchall()

        report.append("REVIEW QUEUE STATUS:")
        for stat in queue_stats:
            report.append(f"  {stat['status']}: {stat['count']} items")
        report.append("")

        # Bias flag reviews
        cursor.execute("""
        SELECT human_reviewed, COUNT(*) as count
        FROM bias_flags
        GROUP BY human_reviewed
        """)
        bias_stats = cursor.fetchall()

        report.append("BIAS FLAG REVIEW STATUS:")
        for stat in bias_stats:
            status = "Reviewed" if stat['human_reviewed'] else "Pending Review"
            report.append(f"  {status}: {stat['count']} flags")
        report.append("")

        # Confidence overrides
        cursor.execute("""
        SELECT COUNT(*) as count
        FROM evidence_confidence
        WHERE manual_override = TRUE
        """)
        override_count = cursor.fetchone()['count']

        report.append(f"CONFIDENCE OVERRIDES: {override_count} manual overrides applied")
        report.append("")

        # Recent review activities
        cursor.execute("""
        SELECT event_type, COUNT(*) as count
        FROM audit_trail
        WHERE event_type = 'manual_review'
        AND timestamp >= datetime('now', '-7 days')
        GROUP BY event_type
        """)
        recent_reviews = cursor.fetchone()

        if recent_reviews:
            report.append(f"RECENT ACTIVITY: {recent_reviews['count']} reviews completed in last 7 days")
        else:
            report.append("RECENT ACTIVITY: No reviews completed in last 7 days")

        return "\n".join(report)

    def close(self):
        """Close connections"""
        self.db.close()
        self.audit_manager.close()
        self.conn.close()


def main():
    """Command line interface for manual review system"""
    import argparse

    parser = argparse.ArgumentParser(description='Manual Review System for Research Articles')
    parser.add_argument('--review-queue', action='store_true', help='Show review queue')
    parser.add_argument('--review-article', type=int, help='Review specific article by ID')
    parser.add_argument('--bias-items', action='store_true', help='Show high bias items')
    parser.add_argument('--low-confidence', action='store_true', help='Show low confidence evidence')
    parser.add_argument('--report', action='store_true', help='Generate review report')

    args = parser.parse_args()

    review_system = ManualReviewSystem()

    try:
        if args.review_queue:
            queue_items = review_system.get_review_queue()
            print(f"Review Queue ({len(queue_items)} items):")
            for item in queue_items:
                print(f"  {item['item_type']} ID {item['item_id']}: {item['review_reason']}")

        elif args.review_article:
            results = review_system.review_article(args.review_article)
            print("\nReview completed:")
            print(json.dumps(results, indent=2))

        elif args.bias_items:
            bias_items = review_system.get_high_bias_items()
            print(f"High Bias Items ({len(bias_items)} items):")
            for item in bias_items:
                print(f"  {item['bias_type']} in {item['title'] or 'Evidence'}: {item['flag_reason']}")

        elif args.low_confidence:
            low_conf_items = review_system.get_low_confidence_evidence()
            print(f"Low Confidence Evidence ({len(low_conf_items)} items):")
            for item in low_conf_items:
                print(f"  Score {item['confidence_score']:.2f}: {item['content'][:100]}...")

        elif args.report:
            report = review_system.generate_review_report()
            print(report)

        else:
            print("Manual Review System - specify an action with --help")

    finally:
        review_system.close()


if __name__ == "__main__":
    main()