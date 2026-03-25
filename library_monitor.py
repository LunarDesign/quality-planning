#!/usr/bin/env python3
"""
Quality Improvement Project - Library Folder Monitor
Real-time monitoring and synchronization system for research library
"""

import os
import time
import threading
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Callable, Set
from dataclasses import dataclass
import json
import hashlib

# Try to import watchdog for file system monitoring
try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler
    WATCHDOG_AVAILABLE = True
except ImportError:
    WATCHDOG_AVAILABLE = False
    print("Warning: watchdog not available. Install watchdog for real-time monitoring.")

from library_importer import LibraryImporter
from research_manager import ResearchArticleDB
from audit_system import AuditManager, AuditEvent, AuditEventType

@dataclass
class FileChangeEvent:
    """File change event information"""
    file_path: str
    event_type: str  # created, modified, deleted, moved
    timestamp: datetime
    file_size: Optional[int] = None
    file_hash: Optional[str] = None
    processed: bool = False
    article_id: Optional[int] = None

@dataclass
class MonitorStatus:
    """Monitor status information"""
    is_running: bool = False
    library_path: str = ""
    last_scan: Optional[datetime] = None
    files_tracked: int = 0
    pending_changes: int = 0
    total_processed: int = 0
    errors: int = 0
    started_at: Optional[datetime] = None
    uptime_seconds: float = 0.0

class LibraryFileHandler(FileSystemEventHandler):
    """Handle file system events for library folder"""

    def __init__(self, monitor: 'LibraryMonitor'):
        self.monitor = monitor
        super().__init__()

    def on_created(self, event):
        if not event.is_directory:
            self.monitor._handle_file_event(event.src_path, "created")

    def on_modified(self, event):
        if not event.is_directory:
            self.monitor._handle_file_event(event.src_path, "modified")

    def on_deleted(self, event):
        if not event.is_directory:
            self.monitor._handle_file_event(event.src_path, "deleted")

    def on_moved(self, event):
        if not event.is_directory:
            self.monitor._handle_file_event(event.dest_path, "moved", event.src_path)

class LibraryMonitor:
    """Real-time monitoring system for library folder"""

    def __init__(self, library_path: str = "library", db_path: str = "research_articles.db"):
        self.library_path = Path(library_path)
        self.db_path = db_path

        # Initialize components
        self.research_db = ResearchArticleDB(db_path)
        self.audit_manager = AuditManager(db_path)
        self.importer = LibraryImporter(db_path, str(library_path))

        # Monitoring state
        self.is_running = False
        self.observer = None
        self.event_handler = None
        self.polling_thread = None
        self.processing_thread = None

        # Event tracking
        self.pending_events: List[FileChangeEvent] = []
        self.processed_files: Dict[str, FileChangeEvent] = {}
        self.file_registry: Dict[str, Dict] = {}  # Track file states
        self.event_lock = threading.Lock()

        # Configuration
        self.auto_process = True
        self.processing_delay = 2.0  # Wait 2 seconds after file change before processing
        self.scan_interval = 300  # Scan every 5 minutes for changes
        self.supported_extensions = self.importer.document_processor.get_supported_formats()

        # Status tracking
        self.status = MonitorStatus(library_path=str(library_path))

        # Load existing file registry
        self._load_file_registry()

    def start_monitoring(self, use_watchdog: bool = True) -> bool:
        """Start monitoring the library folder"""
        if self.is_running:
            print("Monitor is already running")
            return True

        if not self.library_path.exists():
            print(f"Library path does not exist: {self.library_path}")
            return False

        print(f"Starting library monitor for: {self.library_path}")

        self.is_running = True
        self.status.is_running = True
        self.status.started_at = datetime.now()

        # Perform initial scan
        self._perform_initial_scan()

        # Start file system monitoring
        if use_watchdog and WATCHDOG_AVAILABLE:
            self._start_watchdog_monitoring()
        else:
            self._start_polling_monitoring()

        # Start processing thread
        self.processing_thread = threading.Thread(target=self._processing_worker, daemon=True)
        self.processing_thread.start()

        # Log monitoring start
        self._log_monitoring_event("Monitor started", {"method": "watchdog" if use_watchdog and WATCHDOG_AVAILABLE else "polling"})

        print("Library monitoring started successfully")
        return True

    def stop_monitoring(self):
        """Stop monitoring the library folder"""
        if not self.is_running:
            return

        print("Stopping library monitor...")

        self.is_running = False
        self.status.is_running = False

        # Stop watchdog observer
        if self.observer:
            self.observer.stop()
            self.observer.join()
            self.observer = None

        # Stop polling thread
        if self.polling_thread:
            self.polling_thread.join(timeout=5.0)

        # Process any remaining events
        self._process_pending_events()

        # Save file registry
        self._save_file_registry()

        # Log monitoring stop
        self._log_monitoring_event("Monitor stopped", {
            "total_processed": self.status.total_processed,
            "uptime_seconds": (datetime.now() - self.status.started_at).total_seconds() if self.status.started_at else 0
        })

        print("Library monitoring stopped")

    def _start_watchdog_monitoring(self):
        """Start real-time monitoring using watchdog"""
        self.event_handler = LibraryFileHandler(self)
        self.observer = Observer()
        self.observer.schedule(self.event_handler, str(self.library_path), recursive=True)
        self.observer.start()
        print("Real-time file monitoring active (watchdog)")

    def _start_polling_monitoring(self):
        """Start periodic polling monitoring"""
        self.polling_thread = threading.Thread(target=self._polling_worker, daemon=True)
        self.polling_thread.start()
        print(f"Periodic scanning active (every {self.scan_interval} seconds)")

    def _polling_worker(self):
        """Worker thread for periodic scanning"""
        while self.is_running:
            try:
                self._scan_for_changes()
                time.sleep(self.scan_interval)
            except Exception as e:
                print(f"Polling error: {e}")

    def _processing_worker(self):
        """Worker thread for processing file changes"""
        while self.is_running:
            try:
                self._process_pending_events()
                time.sleep(1.0)  # Check for events every second
            except Exception as e:
                print(f"Processing error: {e}")

    def _perform_initial_scan(self):
        """Perform initial scan of library folder"""
        print("Performing initial library scan...")

        current_files = {}
        if self.library_path.exists():
            for file_path in self.library_path.rglob("*"):
                if file_path.is_file() and file_path.suffix.lower() in self.supported_extensions:
                    file_info = self._get_file_info(file_path)
                    current_files[str(file_path)] = file_info

        # Compare with registry to find new/modified/deleted files
        for file_path, file_info in current_files.items():
            if file_path not in self.file_registry:
                # New file
                self._handle_file_event(file_path, "created")
            elif self.file_registry[file_path]["hash"] != file_info["hash"]:
                # Modified file
                self._handle_file_event(file_path, "modified")

        # Find deleted files
        for file_path in list(self.file_registry.keys()):
            if file_path not in current_files:
                self._handle_file_event(file_path, "deleted")

        self.status.last_scan = datetime.now()
        self.status.files_tracked = len(current_files)

        print(f"Initial scan completed: {len(current_files)} files tracked")

    def _scan_for_changes(self):
        """Scan for file changes (polling mode)"""
        if not self.library_path.exists():
            return

        current_files = {}
        for file_path in self.library_path.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in self.supported_extensions:
                file_info = self._get_file_info(file_path)
                current_files[str(file_path)] = file_info

        # Check for changes
        changes_found = 0

        for file_path, file_info in current_files.items():
            if file_path not in self.file_registry:
                self._handle_file_event(file_path, "created")
                changes_found += 1
            elif self.file_registry[file_path]["hash"] != file_info["hash"]:
                self._handle_file_event(file_path, "modified")
                changes_found += 1

        for file_path in list(self.file_registry.keys()):
            if file_path not in current_files:
                self._handle_file_event(file_path, "deleted")
                changes_found += 1

        self.status.last_scan = datetime.now()
        self.status.files_tracked = len(current_files)

        if changes_found > 0:
            print(f"Scan found {changes_found} file changes")

    def _handle_file_event(self, file_path: str, event_type: str, old_path: str = None):
        """Handle a file system event"""
        file_path_obj = Path(file_path)

        # Check if file is supported
        if file_path_obj.suffix.lower() not in self.supported_extensions:
            return

        file_info = self._get_file_info(file_path_obj) if file_path_obj.exists() else {}

        event = FileChangeEvent(
            file_path=file_path,
            event_type=event_type,
            timestamp=datetime.now(),
            file_size=file_info.get("size"),
            file_hash=file_info.get("hash")
        )

        with self.event_lock:
            self.pending_events.append(event)
            self.status.pending_changes = len(self.pending_events)

        print(f"File {event_type}: {file_path_obj.name}")

        # Update file registry
        if event_type in ["created", "modified", "moved"]:
            self.file_registry[file_path] = file_info
        elif event_type == "deleted":
            self.file_registry.pop(file_path, None)

    def _get_file_info(self, file_path: Path) -> Dict:
        """Get file information for tracking"""
        if not file_path.exists():
            return {}

        stat = file_path.stat()

        # Calculate file hash
        file_hash = ""
        try:
            hash_sha256 = hashlib.sha256()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_sha256.update(chunk)
            file_hash = hash_sha256.hexdigest()
        except Exception:
            pass

        return {
            "size": stat.st_size,
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "hash": file_hash
        }

    def _process_pending_events(self):
        """Process pending file change events"""
        if not self.pending_events:
            return

        # Wait for processing delay to avoid processing files that are still being written
        current_time = datetime.now()
        events_to_process = []

        with self.event_lock:
            for event in self.pending_events[:]:
                if (current_time - event.timestamp).total_seconds() >= self.processing_delay:
                    events_to_process.append(event)
                    self.pending_events.remove(event)

        if not events_to_process:
            return

        print(f"Processing {len(events_to_process)} file change events")

        for event in events_to_process:
            try:
                self._process_file_event(event)
                event.processed = True
                self.processed_files[event.file_path] = event
                self.status.total_processed += 1
            except Exception as e:
                print(f"Error processing {event.file_path}: {e}")
                self.status.errors += 1

        self.status.pending_changes = len(self.pending_events)

    def _process_file_event(self, event: FileChangeEvent):
        """Process a single file event"""
        if event.event_type == "deleted":
            # Handle file deletion
            self._handle_file_deletion(event.file_path)

        elif event.event_type in ["created", "modified", "moved"]:
            # Process file with importer
            if self.auto_process:
                status = self.importer.import_document(event.file_path)
                event.article_id = status.article_id

                if status.status == "completed":
                    print(f"Successfully imported: {Path(event.file_path).name}")
                elif status.status == "skipped":
                    print(f"Skipped (duplicate): {Path(event.file_path).name}")
                elif status.status == "failed":
                    print(f"Failed to import: {Path(event.file_path).name}")
                    for error in status.errors:
                        print(f"  Error: {error}")

        # Log event processing
        self._log_monitoring_event("File event processed", {
            "file_path": event.file_path,
            "event_type": event.event_type,
            "article_id": event.article_id,
            "timestamp": event.timestamp.isoformat()
        })

    def _handle_file_deletion(self, file_path: str):
        """Handle file deletion from library"""
        # Find article by file path and mark as deleted or remove
        cursor = self.research_db.conn.cursor()
        cursor.execute("SELECT id FROM articles WHERE file_path = ?", (file_path,))
        result = cursor.fetchone()

        if result:
            article_id = result['id']
            # Option 1: Mark as deleted (preserve data)
            cursor.execute("UPDATE articles SET file_path = ? WHERE id = ?",
                         (f"[DELETED] {file_path}", article_id))
            # Option 2: Actually delete (uncomment if preferred)
            # cursor.execute("DELETE FROM articles WHERE id = ?", (article_id,))
            self.research_db.conn.commit()

            print(f"Marked article as deleted: {Path(file_path).name}")

    def _log_monitoring_event(self, action: str, data: Dict):
        """Log monitoring events to audit system"""
        if not self.audit_manager:
            return

        event = AuditEvent(
            event_type=AuditEventType.ANALYSIS_PERFORMED,  # Reusing for monitoring
            timestamp=datetime.now(),
            user_action=f"Library monitor: {action}",
            data_before=None,
            data_after=json.dumps(data),
            confidence_score=None,
            validation_flags=[],
            source_reference=str(self.library_path),
            notes=f"Monitor action: {action}"
        )

        self.audit_manager.audit_trail.log_event(event, "library_monitor", None)

    def _load_file_registry(self):
        """Load file registry from disk"""
        registry_file = Path(self.db_path).parent / "library_registry.json"
        if registry_file.exists():
            try:
                with open(registry_file, 'r') as f:
                    self.file_registry = json.load(f)
                print(f"Loaded file registry: {len(self.file_registry)} files")
            except Exception as e:
                print(f"Error loading file registry: {e}")

    def _save_file_registry(self):
        """Save file registry to disk"""
        registry_file = Path(self.db_path).parent / "library_registry.json"
        try:
            with open(registry_file, 'w') as f:
                json.dump(self.file_registry, f, indent=2)
        except Exception as e:
            print(f"Error saving file registry: {e}")

    def get_status(self) -> Dict:
        """Get current monitor status"""
        if self.status.started_at:
            self.status.uptime_seconds = (datetime.now() - self.status.started_at).total_seconds()

        return {
            "is_running": self.status.is_running,
            "library_path": self.status.library_path,
            "last_scan": self.status.last_scan.isoformat() if self.status.last_scan else None,
            "files_tracked": self.status.files_tracked,
            "pending_changes": self.status.pending_changes,
            "total_processed": self.status.total_processed,
            "errors": self.status.errors,
            "uptime_seconds": self.status.uptime_seconds,
            "monitoring_method": "watchdog" if self.observer else "polling"
        }

    def get_recent_events(self, hours: int = 24) -> List[Dict]:
        """Get recent file change events"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        recent_events = []

        for event in self.processed_files.values():
            if event.timestamp >= cutoff_time:
                recent_events.append({
                    "file_path": event.file_path,
                    "event_type": event.event_type,
                    "timestamp": event.timestamp.isoformat(),
                    "processed": event.processed,
                    "article_id": event.article_id
                })

        return sorted(recent_events, key=lambda x: x["timestamp"], reverse=True)

    def force_rescan(self):
        """Force a complete rescan of the library"""
        print("Forcing library rescan...")
        self._perform_initial_scan()
        print("Rescan completed")

    def close(self):
        """Close monitor and cleanup"""
        self.stop_monitoring()
        self.research_db.close()
        self.audit_manager.close()
        self.importer.close()


def main():
    """Command line interface for library monitor"""
    import argparse
    import signal
    import sys

    parser = argparse.ArgumentParser(description='Library Folder Monitor')
    parser.add_argument('--library-path', default='library', help='Path to library folder')
    parser.add_argument('--db-path', default='research_articles.db', help='Database path')
    parser.add_argument('--no-watchdog', action='store_true', help='Use polling instead of watchdog')
    parser.add_argument('--status', action='store_true', help='Show monitor status')
    parser.add_argument('--recent-events', type=int, default=24, help='Show recent events (hours)')
    parser.add_argument('--rescan', action='store_true', help='Force library rescan')
    parser.add_argument('--daemon', action='store_true', help='Run as daemon')

    args = parser.parse_args()

    monitor = LibraryMonitor(args.library_path, args.db_path)

    def signal_handler(sig, frame):
        print('\nShutting down monitor...')
        monitor.stop_monitoring()
        monitor.close()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    try:
        if args.status:
            status = monitor.get_status()
            print("Library Monitor Status:")
            print(json.dumps(status, indent=2))

        elif args.recent_events:
            events = monitor.get_recent_events(args.recent_events)
            print(f"Recent events (last {args.recent_events} hours):")
            for event in events:
                print(f"  {event['timestamp']}: {event['event_type']} - {Path(event['file_path']).name}")

        elif args.rescan:
            monitor.force_rescan()

        else:
            # Start monitoring
            success = monitor.start_monitoring(use_watchdog=not args.no_watchdog)
            if not success:
                print("Failed to start monitoring")
                return

            if args.daemon:
                print("Running as daemon... Press Ctrl+C to stop")
                try:
                    while True:
                        time.sleep(60)  # Wake up every minute to check status
                        status = monitor.get_status()
                        if not status["is_running"]:
                            break
                except KeyboardInterrupt:
                    pass
            else:
                print("Monitor started. Press Ctrl+C to stop")
                try:
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    pass

    finally:
        monitor.close()


if __name__ == "__main__":
    main()