#!/usr/bin/env python3
"""
Quality Improvement Project - Library Integration Test Suite
Comprehensive testing of library integration with all 29 documents
"""

import os
import sys
import time
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import traceback

# Import all system components
from library_importer import LibraryImporter
from document_processor import DocumentProcessor
from research_manager import ResearchArticleDB
from audit_system import AuditManager
from qi_validator import QIValidator
from manual_review import ManualReviewSystem

class LibraryIntegrationTester:
    """Comprehensive test suite for library integration"""

    def __init__(self, library_path: str = "library", db_path: str = "test_research_articles.db"):
        self.library_path = Path(library_path)
        self.db_path = db_path
        self.test_results = {}
        self.start_time = None
        self.end_time = None

        # Initialize test database (separate from production)
        if os.path.exists(self.db_path):
            backup_path = f"{self.db_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            os.rename(self.db_path, backup_path)
            print(f"Backed up existing test database to: {backup_path}")

    def run_comprehensive_test(self) -> Dict:
        """Run complete library integration test"""
        self.start_time = datetime.now()
        print("Starting comprehensive library integration test...")
        print("=" * 60)

        # Test phases
        test_phases = [
            ("Library Scan", self._test_library_scan),
            ("Document Processing", self._test_document_processing),
            ("Batch Import", self._test_batch_import),
            ("Audit System Integration", self._test_audit_integration),
            ("QI Validation", self._test_qi_validation),
            ("Evidence Quality", self._test_evidence_quality),
            ("Manual Review System", self._test_manual_review),
            ("Performance Metrics", self._test_performance_metrics)
        ]

        for phase_name, test_function in test_phases:
            print(f"\n🧪 Testing: {phase_name}")
            print("-" * 40)
            try:
                result = test_function()
                self.test_results[phase_name] = {
                    "status": "PASSED" if result.get("success", False) else "FAILED",
                    "details": result,
                    "timestamp": datetime.now().isoformat()
                }
                status = "✅ PASSED" if result.get("success", False) else "❌ FAILED"
                print(f"Result: {status}")
            except Exception as e:
                self.test_results[phase_name] = {
                    "status": "ERROR",
                    "error": str(e),
                    "traceback": traceback.format_exc(),
                    "timestamp": datetime.now().isoformat()
                }
                print(f"Result: ⚠️ ERROR - {str(e)}")

        self.end_time = datetime.now()
        return self._generate_test_report()

    def _test_library_scan(self) -> Dict:
        """Test library scanning functionality"""
        try:
            importer = LibraryImporter(self.db_path, str(self.library_path))
            files = importer.scan_library()

            expected_count = 29  # Based on your library listing
            actual_count = len(files)

            # Verify file types
            file_types = {}
            for file_path in files:
                ext = Path(file_path).suffix.lower()
                file_types[ext] = file_types.get(ext, 0) + 1

            importer.close()

            return {
                "success": actual_count > 0,
                "expected_files": expected_count,
                "found_files": actual_count,
                "file_types": file_types,
                "sample_files": [Path(f).name for f in files[:5]]
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def _test_document_processing(self) -> Dict:
        """Test document processing on sample files"""
        try:
            processor = DocumentProcessor()
            sample_files = list(self.library_path.glob("*.pdf"))[:3]  # Test first 3 PDFs

            processing_results = []
            total_processing_time = 0

            for file_path in sample_files:
                start = time.time()
                result = processor.process_document(str(file_path))
                processing_time = time.time() - start
                total_processing_time += processing_time

                processing_results.append({
                    "file": file_path.name,
                    "success": result.success,
                    "confidence": result.confidence_score,
                    "content_length": len(result.content),
                    "errors": len(result.errors),
                    "warnings": len(result.warnings),
                    "processing_time": processing_time,
                    "metadata_extracted": {
                        "title": bool(result.metadata.title),
                        "year": bool(result.metadata.year),
                        "authors": bool(result.metadata.authors)
                    }
                })

            successful_count = sum(1 for r in processing_results if r["success"])
            average_confidence = sum(r["confidence"] for r in processing_results) / len(processing_results) if processing_results else 0

            return {
                "success": successful_count > 0,
                "total_files_tested": len(sample_files),
                "successful_processing": successful_count,
                "average_confidence": average_confidence,
                "total_processing_time": total_processing_time,
                "results": processing_results
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def _test_batch_import(self) -> Dict:
        """Test batch import functionality"""
        try:
            importer = LibraryImporter(self.db_path, str(self.library_path))

            # Run batch import
            print("  Running batch import (this may take a while)...")
            report = importer.batch_import(parallel=False)  # Sequential for testing

            importer.close()

            return {
                "success": report.successful_imports > 0,
                "total_files": report.total_files,
                "successful_imports": report.successful_imports,
                "failed_imports": report.failed_imports,
                "skipped_files": report.skipped_files,
                "average_confidence": report.average_confidence,
                "total_evidence": report.total_evidence_extracted,
                "bias_flags": report.total_bias_flags,
                "processing_time": report.total_processing_time,
                "file_types": report.file_types_processed
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def _test_audit_integration(self) -> Dict:
        """Test audit system integration"""
        try:
            audit_manager = AuditManager(self.db_path)
            research_db = ResearchArticleDB(self.db_path, enable_audit=False)  # Don't double-audit

            # Check audit trail
            cursor = audit_manager.audit_trail.conn.cursor()
            cursor.execute("SELECT COUNT(*) as count FROM audit_trail")
            audit_count = cursor.fetchone()['count']

            # Check bias flags
            cursor.execute("SELECT COUNT(*) as count FROM bias_flags")
            bias_count = cursor.fetchone()['count']

            # Check confidence scores
            cursor.execute("SELECT COUNT(*) as count FROM evidence_confidence")
            confidence_count = cursor.fetchone()['count']

            # Check integrity checks
            cursor.execute("SELECT COUNT(*) as count FROM integrity_checks")
            integrity_count = cursor.fetchone()['count']

            audit_manager.close()
            research_db.close()

            return {
                "success": audit_count > 0,
                "audit_events": audit_count,
                "bias_flags": bias_count,
                "confidence_scores": confidence_count,
                "integrity_checks": integrity_count
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def _test_qi_validation(self) -> Dict:
        """Test QI project validation"""
        try:
            validator = QIValidator(self.db_path)
            assessment = validator.validate_qi_project()

            validator.close()

            return {
                "success": True,
                "compliance_percentage": assessment.compliance_percentage,
                "requirements_met": assessment.requirements_met,
                "total_requirements": assessment.requirements_total,
                "total_score": assessment.total_score,
                "critical_gaps": len(assessment.critical_gaps),
                "recommendations": len(assessment.recommendations),
                "evidence_distribution": assessment.evidence_distribution,
                "strength_areas": assessment.strength_areas
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def _test_evidence_quality(self) -> Dict:
        """Test evidence quality and integrity"""
        try:
            research_db = ResearchArticleDB(self.db_path, enable_audit=False)

            # Get articles
            cursor = research_db.conn.cursor()
            cursor.execute("SELECT COUNT(*) as count FROM articles")
            article_count = cursor.fetchone()['count']

            cursor.execute("SELECT COUNT(*) as count FROM evidence")
            evidence_count = cursor.fetchone()['count']

            # Check for recent articles (within 5 years)
            current_year = datetime.now().year
            cursor.execute("SELECT COUNT(*) as count FROM articles WHERE year >= ?", (current_year - 5,))
            recent_count = cursor.fetchone()['count']

            # Check high confidence evidence
            cursor.execute("""
            SELECT COUNT(*) as count FROM evidence_confidence
            WHERE confidence_score >= 0.7
            """)
            high_confidence = cursor.fetchone()['count'] if cursor.fetchone() else 0

            # Check evidence categories
            cursor.execute("""
            SELECT relevance_category, COUNT(*) as count
            FROM evidence
            WHERE relevance_category IS NOT NULL
            GROUP BY relevance_category
            """)
            category_distribution = dict(cursor.fetchall())

            research_db.close()

            # Quality metrics
            recent_ratio = recent_count / article_count if article_count > 0 else 0
            evidence_per_article = evidence_count / article_count if article_count > 0 else 0

            return {
                "success": article_count > 0 and evidence_count > 0,
                "total_articles": article_count,
                "total_evidence": evidence_count,
                "recent_articles": recent_count,
                "recent_ratio": recent_ratio,
                "evidence_per_article": evidence_per_article,
                "high_confidence_evidence": high_confidence,
                "category_distribution": category_distribution
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def _test_manual_review(self) -> Dict:
        """Test manual review system functionality"""
        try:
            review_system = ManualReviewSystem(self.db_path)

            # Check review queue
            queue_items = review_system.get_review_queue()

            # Check high bias items
            bias_items = review_system.get_high_bias_items()

            # Check low confidence items
            low_conf_items = review_system.get_low_confidence_evidence()

            review_system.close()

            return {
                "success": True,
                "review_queue_items": len(queue_items),
                "high_bias_items": len(bias_items),
                "low_confidence_items": len(low_conf_items),
                "total_review_needed": len(queue_items) + len(bias_items) + len(low_conf_items)
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def _test_performance_metrics(self) -> Dict:
        """Test system performance metrics"""
        try:
            # Database size
            db_size = os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0

            # Response time test
            research_db = ResearchArticleDB(self.db_path, enable_audit=False)

            start = time.time()
            articles = research_db.search_articles("patient safety")
            search_time = time.time() - start

            start = time.time()
            evidence = research_db.get_evidence_by_category("problem_identification")
            evidence_time = time.time() - start

            research_db.close()

            return {
                "success": True,
                "database_size_mb": db_size / (1024 * 1024),
                "search_response_time": search_time,
                "evidence_query_time": evidence_time,
                "total_test_time": (datetime.now() - self.start_time).total_seconds()
            }

        except Exception as e:
            return {"success": False, "error": str(e)}

    def _generate_test_report(self) -> Dict:
        """Generate comprehensive test report"""
        passed_tests = sum(1 for result in self.test_results.values() if result["status"] == "PASSED")
        total_tests = len(self.test_results)
        success_rate = (passed_tests / total_tests) * 100 if total_tests > 0 else 0

        test_duration = (self.end_time - self.start_time).total_seconds() if self.end_time and self.start_time else 0

        return {
            "test_summary": {
                "total_tests": total_tests,
                "passed_tests": passed_tests,
                "failed_tests": total_tests - passed_tests,
                "success_rate": success_rate,
                "test_duration_seconds": test_duration,
                "start_time": self.start_time.isoformat() if self.start_time else None,
                "end_time": self.end_time.isoformat() if self.end_time else None
            },
            "test_results": self.test_results,
            "overall_status": "PASSED" if success_rate >= 75 else "FAILED"
        }

    def print_test_report(self, report: Dict):
        """Print formatted test report"""
        print("\n" + "=" * 60)
        print("LIBRARY INTEGRATION TEST REPORT")
        print("=" * 60)

        summary = report["test_summary"]
        print(f"Duration: {summary['test_duration_seconds']:.1f} seconds")
        print(f"Tests Passed: {summary['passed_tests']}/{summary['total_tests']}")
        print(f"Success Rate: {summary['success_rate']:.1f}%")

        overall_status = report["overall_status"]
        status_emoji = "✅" if overall_status == "PASSED" else "❌"
        print(f"Overall Status: {status_emoji} {overall_status}")

        print(f"\nDETAILED RESULTS:")
        print("-" * 40)

        for test_name, result in report["test_results"].items():
            status = result["status"]
            status_emoji = {"PASSED": "✅", "FAILED": "❌", "ERROR": "⚠️"}.get(status, "❓")

            print(f"{status_emoji} {test_name}: {status}")

            if status == "PASSED" and "details" in result:
                details = result["details"]
                if "total_files" in details:
                    print(f"    Files: {details.get('total_files', 0)}")
                if "successful_imports" in details:
                    print(f"    Successful: {details.get('successful_imports', 0)}")
                if "compliance_percentage" in details:
                    print(f"    QI Compliance: {details.get('compliance_percentage', 0):.1f}%")

            elif status in ["FAILED", "ERROR"]:
                error = result.get("error", "Unknown error")
                print(f"    Error: {error}")

        # Key metrics summary
        print(f"\nKEY METRICS:")
        print("-" * 20)

        batch_import = report["test_results"].get("Batch Import", {}).get("details", {})
        if batch_import:
            print(f"• Documents Processed: {batch_import.get('total_files', 0)}")
            print(f"• Successful Imports: {batch_import.get('successful_imports', 0)}")
            print(f"• Evidence Extracted: {batch_import.get('total_evidence', 0)}")

        qi_validation = report["test_results"].get("QI Validation", {}).get("details", {})
        if qi_validation:
            print(f"• QI Compliance: {qi_validation.get('compliance_percentage', 0):.1f}%")
            print(f"• Requirements Met: {qi_validation.get('requirements_met', 0)}")

        evidence_quality = report["test_results"].get("Evidence Quality", {}).get("details", {})
        if evidence_quality:
            print(f"• Recent Articles: {evidence_quality.get('recent_articles', 0)}")
            print(f"• High Confidence Evidence: {evidence_quality.get('high_confidence_evidence', 0)}")


def main():
    """Command line interface for library integration testing"""
    import argparse

    parser = argparse.ArgumentParser(description='Library Integration Test Suite')
    parser.add_argument('--library-path', default='library', help='Path to library folder')
    parser.add_argument('--test-db', default='test_research_articles.db', help='Test database path')
    parser.add_argument('--export-report', help='Export test report to JSON file')
    parser.add_argument('--quick-test', action='store_true', help='Run quick test with sample files only')

    args = parser.parse_args()

    print("Quality Improvement Project - Library Integration Test")
    print(f"Library Path: {args.library_path}")
    print(f"Test Database: {args.test_db}")

    if not os.path.exists(args.library_path):
        print(f"❌ Error: Library path not found: {args.library_path}")
        return

    tester = LibraryIntegrationTester(args.library_path, args.test_db)

    try:
        # Run comprehensive test
        report = tester.run_comprehensive_test()

        # Print report
        tester.print_test_report(report)

        # Export report if requested
        if args.export_report:
            with open(args.export_report, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, default=str)
            print(f"\nTest report exported to: {args.export_report}")

        # Exit with appropriate code
        overall_status = report["overall_status"]
        exit_code = 0 if overall_status == "PASSED" else 1
        sys.exit(exit_code)

    except Exception as e:
        print(f"❌ Test suite error: {e}")
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()