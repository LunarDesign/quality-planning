#!/usr/bin/env python3
"""
Quality Improvement Project - Document Processing Engine
Comprehensive document processing with PDF/DOCX support and metadata extraction
"""

import os
import re
import hashlib
import mimetypes
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path
from dataclasses import dataclass
import json

# Import PDF processing libraries with fallbacks
try:
    import PyPDF2
    from pdfplumber import PDF
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
    print("Warning: PDF processing libraries not available. Install PyPDF2 and pdfplumber for PDF support.")

# Import DOCX processing
try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False
    print("Warning: python-docx not available. Install python-docx for DOCX support.")

# Import audit system
from audit_system import AuditManager, AuditEvent, AuditEventType

@dataclass
class DocumentMetadata:
    """Structure for document metadata"""
    title: Optional[str] = None
    authors: List[str] = None
    journal: Optional[str] = None
    year: Optional[int] = None
    doi: Optional[str] = None
    abstract: Optional[str] = None
    keywords: List[str] = None
    document_type: str = "unknown"
    language: str = "en"
    page_count: Optional[int] = None
    file_size: Optional[int] = None
    creation_date: Optional[datetime] = None
    modification_date: Optional[datetime] = None

@dataclass
class ProcessingResult:
    """Structure for document processing results"""
    success: bool
    file_path: str
    file_hash: str
    metadata: DocumentMetadata
    content: str
    processing_time: float
    errors: List[str]
    warnings: List[str]
    confidence_score: float
    audit_events: List[str]

class DocumentProcessor:
    """Main document processing engine"""

    def __init__(self, audit_manager: AuditManager = None):
        self.audit_manager = audit_manager
        self.supported_formats = self._get_supported_formats()

    def _get_supported_formats(self) -> List[str]:
        """Get list of supported file formats"""
        formats = [".txt", ".md"]

        if PDF_AVAILABLE:
            formats.extend([".pdf"])

        if DOCX_AVAILABLE:
            formats.extend([".docx", ".doc"])

        return formats

    def process_document(self, file_path: str) -> ProcessingResult:
        """Process a single document with comprehensive validation"""
        start_time = datetime.now()
        file_path = Path(file_path)

        if not file_path.exists():
            return ProcessingResult(
                success=False,
                file_path=str(file_path),
                file_hash="",
                metadata=DocumentMetadata(),
                content="",
                processing_time=0.0,
                errors=["File not found"],
                warnings=[],
                confidence_score=0.0,
                audit_events=[]
            )

        # Calculate file hash for integrity
        file_hash = self._calculate_file_hash(file_path)

        # Get basic file info
        stat = file_path.stat()
        metadata = DocumentMetadata(
            file_size=stat.st_size,
            creation_date=datetime.fromtimestamp(stat.st_ctime),
            modification_date=datetime.fromtimestamp(stat.st_mtime)
        )

        errors = []
        warnings = []
        content = ""
        confidence_score = 0.5  # Default confidence

        try:
            # Determine file type and process accordingly
            file_extension = file_path.suffix.lower()

            if file_extension == ".pdf" and PDF_AVAILABLE:
                result = self._process_pdf(file_path, metadata)
                content, pdf_metadata, pdf_errors, pdf_warnings = result
                metadata.__dict__.update(pdf_metadata.__dict__)
                errors.extend(pdf_errors)
                warnings.extend(pdf_warnings)

            elif file_extension in [".docx", ".doc"] and DOCX_AVAILABLE:
                result = self._process_docx(file_path, metadata)
                content, docx_metadata, docx_errors, docx_warnings = result
                metadata.__dict__.update(docx_metadata.__dict__)
                errors.extend(docx_errors)
                warnings.extend(docx_warnings)

            elif file_extension in [".txt", ".md"]:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()

            else:
                errors.append(f"Unsupported file format: {file_extension}")

            # Extract metadata from content if not already found
            if content and not metadata.title:
                extracted_metadata = self._extract_metadata_from_content(content)
                for key, value in extracted_metadata.__dict__.items():
                    if value and not getattr(metadata, key):
                        setattr(metadata, key, value)

            # Calculate confidence score based on extraction quality
            confidence_score = self._calculate_confidence_score(content, metadata, errors, warnings)

            # Validate content quality
            quality_issues = self._validate_content_quality(content)
            warnings.extend(quality_issues)

        except Exception as e:
            errors.append(f"Processing error: {str(e)}")

        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds()

        # Log audit event if audit manager available
        audit_events = []
        if self.audit_manager:
            audit_event = AuditEvent(
                event_type=AuditEventType.ARTICLE_ADDED,
                timestamp=datetime.now(),
                user_action="Document processed from library",
                data_before=None,
                data_after=json.dumps({
                    "file_path": str(file_path),
                    "file_hash": file_hash,
                    "metadata": metadata.__dict__,
                    "content_length": len(content)
                }),
                confidence_score=confidence_score,
                validation_flags=errors + warnings,
                source_reference=str(file_path),
                notes=f"Processing time: {processing_time:.2f}s"
            )

            event_id = self.audit_manager.audit_trail.log_event(audit_event, "library_processing", None)
            audit_events.append(f"Audit event logged: {event_id}")

        return ProcessingResult(
            success=len(errors) == 0,
            file_path=str(file_path),
            file_hash=file_hash,
            metadata=metadata,
            content=content,
            processing_time=processing_time,
            errors=errors,
            warnings=warnings,
            confidence_score=confidence_score,
            audit_events=audit_events
        )

    def _process_pdf(self, file_path: Path, metadata: DocumentMetadata) -> Tuple[str, DocumentMetadata, List[str], List[str]]:
        """Process PDF document with multiple extraction methods"""
        content = ""
        errors = []
        warnings = []

        try:
            # Try pdfplumber first (better for tables and layout)
            if PDF_AVAILABLE:
                try:
                    import pdfplumber
                    with pdfplumber.open(file_path) as pdf:
                        pages = []
                        metadata.page_count = len(pdf.pages)

                        for i, page in enumerate(pdf.pages):
                            try:
                                page_text = page.extract_text()
                                if page_text:
                                    pages.append(page_text)
                                else:
                                    warnings.append(f"No text extracted from page {i+1}")
                            except Exception as e:
                                warnings.append(f"Error extracting page {i+1}: {str(e)}")

                        content = "\n\n".join(pages)

                        # Extract metadata from first page if possible
                        if pdf.metadata:
                            if pdf.metadata.get('Title'):
                                metadata.title = pdf.metadata['Title']
                            if pdf.metadata.get('Author'):
                                metadata.authors = [pdf.metadata['Author']]
                            if pdf.metadata.get('CreationDate'):
                                try:
                                    metadata.creation_date = pdf.metadata['CreationDate']
                                except:
                                    pass

                except Exception as e:
                    errors.append(f"pdfplumber extraction failed: {str(e)}")

            # Fallback to PyPDF2 if pdfplumber fails
            if not content and PDF_AVAILABLE:
                try:
                    import PyPDF2
                    with open(file_path, 'rb') as pdf_file:
                        pdf_reader = PyPDF2.PdfReader(pdf_file)
                        metadata.page_count = len(pdf_reader.pages)

                        pages = []
                        for i, page in enumerate(pdf_reader.pages):
                            try:
                                page_text = page.extract_text()
                                if page_text:
                                    pages.append(page_text)
                            except Exception as e:
                                warnings.append(f"PyPDF2 error on page {i+1}: {str(e)}")

                        content = "\n\n".join(pages)

                        # Extract metadata
                        if pdf_reader.metadata:
                            if pdf_reader.metadata.get('/Title'):
                                metadata.title = pdf_reader.metadata['/Title']
                            if pdf_reader.metadata.get('/Author'):
                                metadata.authors = [pdf_reader.metadata['/Author']]

                except Exception as e:
                    errors.append(f"PyPDF2 extraction failed: {str(e)}")

            # Check for OCR indicators
            if content:
                ocr_score = self._detect_ocr_quality(content)
                if ocr_score < 0.7:
                    warnings.append(f"Possible OCR errors detected (quality: {ocr_score:.2f})")

        except Exception as e:
            errors.append(f"PDF processing error: {str(e)}")

        metadata.document_type = "pdf"
        return content, metadata, errors, warnings

    def _process_docx(self, file_path: Path, metadata: DocumentMetadata) -> Tuple[str, DocumentMetadata, List[str], List[str]]:
        """Process DOCX document"""
        content = ""
        errors = []
        warnings = []

        try:
            if DOCX_AVAILABLE:
                from docx import Document
                doc = Document(file_path)

                # Extract text from paragraphs
                paragraphs = []
                for paragraph in doc.paragraphs:
                    if paragraph.text.strip():
                        paragraphs.append(paragraph.text.strip())

                content = "\n\n".join(paragraphs)

                # Extract metadata from document properties
                if doc.core_properties.title:
                    metadata.title = doc.core_properties.title
                if doc.core_properties.author:
                    metadata.authors = [doc.core_properties.author]
                if doc.core_properties.created:
                    metadata.creation_date = doc.core_properties.created
                if doc.core_properties.modified:
                    metadata.modification_date = doc.core_properties.modified

                metadata.document_type = "docx"

            else:
                errors.append("DOCX processing not available - install python-docx")

        except Exception as e:
            errors.append(f"DOCX processing error: {str(e)}")

        return content, metadata, errors, warnings

    def _extract_metadata_from_content(self, content: str) -> DocumentMetadata:
        """Extract metadata from document content using pattern matching"""
        metadata = DocumentMetadata()

        # Extract DOI
        doi_pattern = r'(?:doi:|DOI:?)\s*(?:https?://(?:dx\.)?doi\.org/)?(10\.\d+/[^\s]+)'
        doi_match = re.search(doi_pattern, content, re.IGNORECASE)
        if doi_match:
            metadata.doi = doi_match.group(1)

        # Extract year (look for 4-digit years in common formats)
        year_patterns = [
            r'\b(20\d{2})\b',  # 2000-2099
            r'\b(19\d{2})\b',  # 1900-1999
        ]
        for pattern in year_patterns:
            matches = re.findall(pattern, content)
            if matches:
                # Take the most common year found
                year_counts = {}
                for year in matches:
                    year_int = int(year)
                    if 1950 <= year_int <= datetime.now().year:
                        year_counts[year_int] = year_counts.get(year_int, 0) + 1
                if year_counts:
                    metadata.year = max(year_counts.keys(), key=lambda x: year_counts[x])
                break

        # Extract title (usually the first substantial line)
        lines = [line.strip() for line in content.split('\n') if line.strip()]
        if lines:
            # Look for title patterns
            for line in lines[:10]:  # Check first 10 lines
                if len(line) > 20 and len(line) < 200:  # Reasonable title length
                    if not re.match(r'^(abstract|introduction|background)', line, re.IGNORECASE):
                        metadata.title = line
                        break

        # Extract abstract
        abstract_pattern = r'(?:abstract|summary)[:.]?\s*(.{100,1000}?)(?:\n\s*\n|\n\s*(?:keywords|introduction|background))'
        abstract_match = re.search(abstract_pattern, content, re.IGNORECASE | re.DOTALL)
        if abstract_match:
            metadata.abstract = abstract_match.group(1).strip()

        # Extract keywords
        keyword_pattern = r'(?:keywords?|key\s*words?)[:.]?\s*([^\n.]+)'
        keyword_match = re.search(keyword_pattern, content, re.IGNORECASE)
        if keyword_match:
            keywords = re.split(r'[,;]', keyword_match.group(1))
            metadata.keywords = [kw.strip() for kw in keywords if kw.strip()]

        # Determine document type based on content
        if re.search(r'\babstract\b.*\bmethod\b.*\bresult\b.*\bconclusion\b', content, re.IGNORECASE | re.DOTALL):
            metadata.document_type = "research_article"
        elif re.search(r'\bchapter\b.*\btable of contents\b', content, re.IGNORECASE):
            metadata.document_type = "book"
        elif re.search(r'\breview\b.*\bmeta-analysis\b', content, re.IGNORECASE):
            metadata.document_type = "systematic_review"
        else:
            metadata.document_type = "article"

        return metadata

    def _detect_ocr_quality(self, content: str) -> float:
        """Detect OCR quality issues and return confidence score"""
        if not content:
            return 0.0

        total_chars = len(content)
        issues = 0

        # Check for common OCR errors
        ocr_patterns = [
            r'\b[a-z]{1}[A-Z]{1}[a-z]+',  # Mixed case within words
            r'\d+[a-z]+\d+',              # Numbers mixed with letters
            r'[^\w\s]{3,}',               # Multiple special characters
            r'\b[A-Z]{1}[a-z]{1}[A-Z]',   # Alternating case
            r'\s{3,}',                    # Excessive whitespace
        ]

        for pattern in ocr_patterns:
            matches = len(re.findall(pattern, content))
            issues += matches

        # Calculate quality score (lower issues = higher quality)
        if total_chars == 0:
            return 0.0

        issue_ratio = issues / total_chars
        quality_score = max(0.0, 1.0 - (issue_ratio * 10))  # Scale factor of 10

        return min(1.0, quality_score)

    def _validate_content_quality(self, content: str) -> List[str]:
        """Validate content quality and return list of issues"""
        issues = []

        if not content:
            issues.append("No content extracted")
            return issues

        # Check content length
        word_count = len(content.split())
        if word_count < 100:
            issues.append(f"Very short content ({word_count} words)")
        elif word_count < 500:
            issues.append(f"Short content ({word_count} words) - may be incomplete")

        # Check for encoding issues
        if '�' in content or '\ufffd' in content:
            issues.append("Encoding issues detected (replacement characters found)")

        # Check for repetitive content
        lines = content.split('\n')
        unique_lines = set(line.strip() for line in lines if line.strip())
        if len(lines) > 0 and len(unique_lines) / len(lines) < 0.8:
            issues.append("Repetitive content detected - possible extraction error")

        # Check for missing structure
        if not re.search(r'\n\s*\n', content):
            issues.append("No paragraph breaks detected - formatting may be lost")

        return issues

    def _calculate_confidence_score(self, content: str, metadata: DocumentMetadata,
                                   errors: List[str], warnings: List[str]) -> float:
        """Calculate overall confidence score for processing results"""
        score = 1.0

        # Penalty for errors and warnings
        score -= len(errors) * 0.2
        score -= len(warnings) * 0.1

        # Bonus for metadata completeness
        metadata_fields = [metadata.title, metadata.authors, metadata.year, metadata.doi]
        completed_fields = sum(1 for field in metadata_fields if field)
        metadata_bonus = completed_fields * 0.05

        # Content quality bonus
        if content:
            word_count = len(content.split())
            if word_count > 1000:
                score += 0.1
            elif word_count > 500:
                score += 0.05

            # OCR quality consideration
            if metadata.document_type == "pdf":
                ocr_quality = self._detect_ocr_quality(content)
                score *= ocr_quality

        score += metadata_bonus
        return max(0.0, min(1.0, score))

    def _calculate_file_hash(self, file_path: Path) -> str:
        """Calculate SHA256 hash of file for integrity checking"""
        hash_sha256 = hashlib.sha256()
        try:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_sha256.update(chunk)
            return hash_sha256.hexdigest()
        except Exception:
            return ""

    def get_supported_formats(self) -> List[str]:
        """Get list of supported file formats"""
        return self.supported_formats

    def is_supported_format(self, file_path: str) -> bool:
        """Check if file format is supported"""
        return Path(file_path).suffix.lower() in self.supported_formats


def main():
    """Command line interface for document processor"""
    import argparse

    parser = argparse.ArgumentParser(description='Document Processing Engine')
    parser.add_argument('file_path', help='Path to document to process')
    parser.add_argument('--output', help='Output file for results (JSON)')
    parser.add_argument('--verbose', action='store_true', help='Verbose output')

    args = parser.parse_args()

    # Initialize processor
    audit_manager = None
    if os.path.exists("research_articles.db"):
        try:
            from audit_system import AuditManager
            audit_manager = AuditManager()
        except ImportError:
            pass

    processor = DocumentProcessor(audit_manager)

    # Process document
    result = processor.process_document(args.file_path)

    if args.verbose:
        print(f"Processing Results for: {result.file_path}")
        print(f"Success: {result.success}")
        print(f"Processing Time: {result.processing_time:.2f}s")
        print(f"Confidence Score: {result.confidence_score:.3f}")
        print(f"Content Length: {len(result.content)} characters")
        print(f"Errors: {len(result.errors)}")
        print(f"Warnings: {len(result.warnings)}")

        if result.metadata.title:
            print(f"Title: {result.metadata.title}")
        if result.metadata.authors:
            print(f"Authors: {', '.join(result.metadata.authors)}")
        if result.metadata.year:
            print(f"Year: {result.metadata.year}")
        if result.metadata.doi:
            print(f"DOI: {result.metadata.doi}")

        if result.errors:
            print("\nErrors:")
            for error in result.errors:
                print(f"  - {error}")

        if result.warnings:
            print("\nWarnings:")
            for warning in result.warnings:
                print(f"  - {warning}")

    else:
        print(f"Processed: {result.file_path}")
        print(f"Success: {result.success}, Confidence: {result.confidence_score:.3f}")

    # Save results if requested
    if args.output:
        output_data = {
            "file_path": result.file_path,
            "success": result.success,
            "metadata": result.metadata.__dict__,
            "content_preview": result.content[:500],
            "processing_time": result.processing_time,
            "confidence_score": result.confidence_score,
            "errors": result.errors,
            "warnings": result.warnings
        }

        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, default=str)

        print(f"Results saved to: {args.output}")


if __name__ == "__main__":
    main()