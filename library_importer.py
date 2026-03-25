#!/usr/bin/env python3
"""
Quality Improvement Project - Library Batch Import System
Comprehensive batch processing system for importing research library documents
"""

import os
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, asdict
import concurrent.futures
from threading import Lock
import sqlite3

from document_processor import DocumentProcessor, ProcessingResult
from research_manager import ResearchArticleDB, ArticleAnalyzer
from audit_system import AuditManager, AuditEvent, AuditEventType

@dataclass
class ImportStatus:
    """Track import status for each document"""
    file_path: str
    file_name: str
    file_size: int
    status: str  # pending, processing, completed, failed, skipped
    article_id: Optional[int] = None
    processing_time: float = 0.0
    confidence_score: float = 0.0
    errors: List[str] = None
    warnings: List[str] = None
    evidence_count: int = 0
    bias_flags: int = 0
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    def __post_init__(self):
        if self.errors is None:
            self.errors = []
        if self.warnings is None:
            self.warnings = []

@dataclass
class BatchImportReport:
    """Comprehensive batch import report"""
    library_path: str
    total_files: int
    processed_files: int
    successful_imports: int
    failed_imports: int
    skipped_files: int
    total_processing_time: float
    average_confidence: float
    total_evidence_extracted: int
    total_bias_flags: int
    high_confidence_count: int
    low_confidence_count: int
    errors_by_type: Dict[str, int]
    warnings_by_type: Dict[str, int]
    file_types_processed: Dict[str, int]
    started_at: datetime
    completed_at: Optional[datetime] = None

class LibraryImporter:
    """Batch import system for research library"""

    def __init__(self, db_path: str = "research_articles.db", library_path: str = "library"):
        self.db_path = db_path
        self.library_path = Path(library_path)

        # Initialize components
        self.research_db = ResearchArticleDB(db_path)
        self.audit_manager = AuditManager(db_path)
        self.document_processor = DocumentProcessor(self.audit_manager)
        self.article_analyzer = ArticleAnalyzer()

        # Progress tracking
        self.import_statuses: Dict[str, ImportStatus] = {}
        self.progress_lock = Lock()
        self.batch_report: Optional[BatchImportReport] = None

        # Processing options
        self.skip_duplicates = True
        self.max_workers = 2  # Conservative for stability
        self.chunk_size = 1024 * 1024  # 1MB chunks for progress tracking

    def scan_library(self) -> List[str]:
        """Scan library folder and return list of processable files"""
        if not self.library_path.exists():
            raise FileNotFoundError(f"Library path not found: {self.library_path}")

        supported_extensions = self.document_processor.get_supported_formats()
        files = []

        for file_path in self.library_path.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
                files.append(str(file_path))

        return sorted(files)

    def check_for_duplicates(self, file_path: str, file_hash: str) -> Optional[int]:
        """Check if document already exists in database"""
        cursor = self.research_db.conn.cursor()

        # Check by file hash first (most reliable)
        cursor.execute("SELECT id FROM articles WHERE file_path = ? OR hash_id = ?",
                      (file_path, file_hash))
        result = cursor.fetchone()

        return result['id'] if result else None

    def import_document(self, file_path: str) -> ImportStatus:
        """Import a single document with comprehensive processing"""
        file_path_obj = Path(file_path)
        status = ImportStatus(
            file_path=file_path,
            file_name=file_path_obj.name,
            file_size=file_path_obj.stat().st_size if file_path_obj.exists() else 0,
            status="processing",
            started_at=datetime.now()
        )

        try:
            # Process document
            processing_result = self.document_processor.process_document(file_path)

            if not processing_result.success:
                status.status = "failed"
                status.errors = processing_result.errors
                status.warnings = processing_result.warnings
                status.completed_at = datetime.now()
                status.processing_time = processing_result.processing_time
                return status

            # Check for duplicates
            if self.skip_duplicates:
                duplicate_id = self.check_for_duplicates(file_path, processing_result.file_hash)
                if duplicate_id:
                    status.status = "skipped"
                    status.article_id = duplicate_id
                    status.warnings.append(f"Duplicate of existing article ID {duplicate_id}")
                    status.completed_at = datetime.now()
                    return status

            # Prepare article data
            article_data = {
                'title': processing_result.metadata.title or file_path_obj.stem,
                'authors': ', '.join(processing_result.metadata.authors) if processing_result.metadata.authors else '',
                'journal': processing_result.metadata.journal or '',
                'year': processing_result.metadata.year,
                'doi': processing_result.metadata.doi or '',
                'abstract': processing_result.metadata.abstract or '',
                'full_text': processing_result.content,
                'keywords': ', '.join(processing_result.metadata.keywords) if processing_result.metadata.keywords else '',
                'category': self._determine_qi_category(processing_result.content),
                'file_path': file_path,
                'hash_id': processing_result.file_hash
            }

            # Add article to database
            article_id = self.research_db.add_article(article_data)
            status.article_id = article_id

            # Extract evidence using analyzer
            if processing_result.content:
                evidence_list = self.article_analyzer.extract_evidence(
                    processing_result.content, article_id
                )

                evidence_count = 0
                bias_flags = 0

                for evidence in evidence_list:
                    self.research_db.add_evidence(article_id, evidence)
                    evidence_count += 1

                    # Check for bias flags (this would be done by audit system)
                    if 'bias' in evidence.get('notes', '').lower():
                        bias_flags += 1

                status.evidence_count = evidence_count
                status.bias_flags = bias_flags

            # Update status
            status.status = "completed"
            status.confidence_score = processing_result.confidence_score
            status.errors = processing_result.errors
            status.warnings = processing_result.warnings
            status.processing_time = processing_result.processing_time
            status.completed_at = datetime.now()

        except Exception as e:
            status.status = "failed"
            status.errors.append(f"Import error: {str(e)}")
            status.completed_at = datetime.now()

        return status

    def _determine_qi_category(self, content: str) -> str:
        """Determine QI category based on content analysis"""
        if not content:
            return "general"

        content_lower = content.lower()

        # Use existing analyzer logic
        analysis = self.article_analyzer.analyze_text(content)

        if analysis["categories"]:
            return analysis["categories"][0]

        # Fallback logic
        qi_indicators = {
            "problem_identification": ["patient safety", "adverse events", "clinical problem"],
            "qi_methodology": ["pdsa", "lean", "six sigma", "quality improvement"],
            "evidence_based_practice": ["evidence based", "systematic review", "meta-analysis"],
            "implementation_planning": ["implementation", "change management"],
            "communication_flow": ["communication", "organizational", "team"],
            "patient_outcomes": ["patient outcomes", "clinical outcomes", "mortality"],
        }

        for category, keywords in qi_indicators.items():
            if any(keyword in content_lower for keyword in keywords):
                return category

        return "general"

    def batch_import(self, parallel: bool = True, progress_callback = None) -> BatchImportReport:
        """Import entire library with progress tracking"""
        start_time = datetime.now()

        # Scan library
        files_to_process = self.scan_library()

        if not files_to_process:
            raise ValueError(f"No processable files found in {self.library_path}")

        print(f"Found {len(files_to_process)} files to process in library")

        # Initialize batch report
        self.batch_report = BatchImportReport(
            library_path=str(self.library_path),
            total_files=len(files_to_process),
            processed_files=0,
            successful_imports=0,
            failed_imports=0,
            skipped_files=0,
            total_processing_time=0.0,
            average_confidence=0.0,
            total_evidence_extracted=0,
            total_bias_flags=0,
            high_confidence_count=0,
            low_confidence_count=0,
            errors_by_type={},
            warnings_by_type={},
            file_types_processed={},
            started_at=start_time
        )

        # Initialize status tracking
        for file_path in files_to_process:
            file_obj = Path(file_path)
            self.import_statuses[file_path] = ImportStatus(
                file_path=file_path,
                file_name=file_obj.name,
                file_size=file_obj.stat().st_size,
                status="pending"
            )

        # Process files
        if parallel and len(files_to_process) > 1:
            self._process_files_parallel(files_to_process, progress_callback)
        else:
            self._process_files_sequential(files_to_process, progress_callback)

        # Finalize report
        self._finalize_batch_report()

        # Log batch import completion
        self._log_batch_completion()

        return self.batch_report

    def _process_files_parallel(self, files: List[str], progress_callback = None):
        """Process files in parallel with thread safety"""
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_file = {
                executor.submit(self.import_document, file_path): file_path
                for file_path in files
            }

            for future in concurrent.futures.as_completed(future_to_file):
                file_path = future_to_file[future]
                try:
                    status = future.result()
                    with self.progress_lock:
                        self.import_statuses[file_path] = status
                        self._update_progress(progress_callback)
                except Exception as e:
                    with self.progress_lock:
                        self.import_statuses[file_path].status = "failed"
                        self.import_statuses[file_path].errors.append(f"Processing exception: {str(e)}")
                        self._update_progress(progress_callback)

    def _process_files_sequential(self, files: List[str], progress_callback = None):
        """Process files sequentially"""
        for file_path in files:
            status = self.import_document(file_path)
            self.import_statuses[file_path] = status
            self._update_progress(progress_callback)

    def _update_progress(self, progress_callback = None):
        """Update progress statistics"""
        if not self.batch_report:
            return

        completed_statuses = [s for s in self.import_statuses.values() if s.status in ['completed', 'failed', 'skipped']]
        self.batch_report.processed_files = len(completed_statuses)

        if progress_callback:
            progress_callback(self.batch_report.processed_files, self.batch_report.total_files)

        # Print progress
        progress_pct = (self.batch_report.processed_files / self.batch_report.total_files) * 100
        print(f"Progress: {self.batch_report.processed_files}/{self.batch_report.total_files} ({progress_pct:.1f}%)")

    def _finalize_batch_report(self):
        """Calculate final batch import statistics"""
        if not self.batch_report:
            return

        self.batch_report.completed_at = datetime.now()

        # Aggregate statistics
        confidence_scores = []
        total_processing_time = 0.0

        for status in self.import_statuses.values():
            if status.status == "completed":
                self.batch_report.successful_imports += 1
                confidence_scores.append(status.confidence_score)
                self.batch_report.total_evidence_extracted += status.evidence_count
                self.batch_report.total_bias_flags += status.bias_flags

                if status.confidence_score >= 0.75:
                    self.batch_report.high_confidence_count += 1
                elif status.confidence_score <= 0.5:
                    self.batch_report.low_confidence_count += 1

            elif status.status == "failed":
                self.batch_report.failed_imports += 1

            elif status.status == "skipped":
                self.batch_report.skipped_files += 1

            total_processing_time += status.processing_time

            # Aggregate errors and warnings
            for error in status.errors:
                error_type = error.split(':')[0] if ':' in error else 'General'
                self.batch_report.errors_by_type[error_type] = self.batch_report.errors_by_type.get(error_type, 0) + 1

            for warning in status.warnings:
                warning_type = warning.split(':')[0] if ':' in warning else 'General'
                self.batch_report.warnings_by_type[warning_type] = self.batch_report.warnings_by_type.get(warning_type, 0) + 1

            # File type tracking
            file_ext = Path(status.file_path).suffix.lower()
            self.batch_report.file_types_processed[file_ext] = self.batch_report.file_types_processed.get(file_ext, 0) + 1

        # Calculate averages
        self.batch_report.total_processing_time = total_processing_time
        if confidence_scores:
            self.batch_report.average_confidence = sum(confidence_scores) / len(confidence_scores)

    def _log_batch_completion(self):
        """Log batch import completion to audit system"""
        if not self.audit_manager or not self.batch_report:
            return

        event = AuditEvent(
            event_type=AuditEventType.DATA_EXPORTED,  # Reusing for batch operations
            timestamp=datetime.now(),
            user_action="Batch library import completed",
            data_before=None,
            data_after=json.dumps({
                "total_files": self.batch_report.total_files,
                "successful_imports": self.batch_report.successful_imports,
                "failed_imports": self.batch_report.failed_imports,
                "average_confidence": self.batch_report.average_confidence,
                "processing_time": self.batch_report.total_processing_time
            }),
            confidence_score=self.batch_report.average_confidence,
            validation_flags=[],
            source_reference=str(self.library_path),
            notes=f"Batch import: {self.batch_report.successful_imports} successful, {self.batch_report.failed_imports} failed"
        )

        self.audit_manager.audit_trail.log_event(event, "batch_import", None)

    def get_import_status(self, file_path: str = None) -> Dict:
        """Get import status for specific file or all files"""
        if file_path:
            return asdict(self.import_statuses.get(file_path, {}))

        return {path: asdict(status) for path, status in self.import_statuses.items()}

    def get_batch_report(self) -> Optional[Dict]:
        """Get comprehensive batch import report"""
        if not self.batch_report:
            return None

        return asdict(self.batch_report)

    def export_batch_report(self, output_file: str = None) -> str:
        """Export batch report to JSON file"""
        if not self.batch_report:
            raise ValueError("No batch import has been completed")

        if not output_file:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"library_import_report_{timestamp}.json"

        report_data = {
            "batch_report": asdict(self.batch_report),
            "import_statuses": {path: asdict(status) for path, status in self.import_statuses.items()},
            "generated_at": datetime.now().isoformat()
        }

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, default=str)

        return output_file

    def close(self):
        """Close all database connections"""
        self.research_db.close()
        self.audit_manager.close()


def main():
    """Command line interface for library importer"""
    import argparse

    parser = argparse.ArgumentParser(description='Library Batch Import System')
    parser.add_argument('--library-path', default='library', help='Path to library folder')
    parser.add_argument('--db-path', default='research_articles.db', help='Database path')
    parser.add_argument('--parallel', action='store_true', help='Process files in parallel')
    parser.add_argument('--skip-duplicates', action='store_true', default=True, help='Skip duplicate files')
    parser.add_argument('--export-report', help='Export report to file')
    parser.add_argument('--scan-only', action='store_true', help='Only scan library, do not import')

    args = parser.parse_args()

    importer = LibraryImporter(args.db_path, args.library_path)
    importer.skip_duplicates = args.skip_duplicates

    try:
        if args.scan_only:
            files = importer.scan_library()
            print(f"Found {len(files)} processable files:")
            for file_path in files:
                file_size = Path(file_path).stat().st_size
                print(f"  {file_path} ({file_size:,} bytes)")
        else:
            print(f"Starting batch import from: {args.library_path}")

            def progress_callback(current, total):
                print(f"Progress: {current}/{total} files processed")

            report = importer.batch_import(
                parallel=args.parallel,
                progress_callback=progress_callback
            )

            # Print summary
            print(f"\n{'='*60}")
            print("BATCH IMPORT COMPLETED")
            print(f"{'='*60}")
            print(f"Total Files: {report.total_files}")
            print(f"Successful Imports: {report.successful_imports}")
            print(f"Failed Imports: {report.failed_imports}")
            print(f"Skipped Files: {report.skipped_files}")
            print(f"Average Confidence: {report.average_confidence:.3f}")
            print(f"Total Processing Time: {report.total_processing_time:.2f}s")
            print(f"Evidence Extracted: {report.total_evidence_extracted}")
            print(f"Bias Flags: {report.total_bias_flags}")

            if report.errors_by_type:
                print(f"\nErrors by Type:")
                for error_type, count in report.errors_by_type.items():
                    print(f"  {error_type}: {count}")

            if report.warnings_by_type:
                print(f"\nWarnings by Type:")
                for warning_type, count in report.warnings_by_type.items():
                    print(f"  {warning_type}: {count}")

            # Export report if requested
            if args.export_report:
                filename = importer.export_batch_report(args.export_report)
                print(f"\nReport exported to: {filename}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        importer.close()


if __name__ == "__main__":
    main()