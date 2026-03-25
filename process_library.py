#!/usr/bin/env python3
"""Quick library processing without Python dependencies"""

import os
import sqlite3
import json
import hashlib
from datetime import datetime
from pathlib import Path

def init_db():
    conn = sqlite3.connect("research_articles.db")
    conn.execute("""CREATE TABLE IF NOT EXISTS articles (
        id INTEGER PRIMARY KEY,
        title TEXT,
        authors TEXT,
        year INTEGER,
        file_path TEXT,
        file_name TEXT,
        file_size INTEGER,
        processed_at TIMESTAMP,
        status TEXT
    )""")
    conn.commit()
    return conn

def scan_library():
    library = Path("library")
    files = list(library.glob("*.pdf")) + list(library.glob("*.docx"))
    print(f"Found {len(files)} files")

    conn = init_db()

    for i, file_path in enumerate(files, 1):
        try:
            stat = file_path.stat()

            # Basic metadata from filename
            name = file_path.stem
            title = name.replace("_", " ").replace("-", " ")[:200]

            # Extract year from filename if possible
            year = None
            for word in name.split():
                if word.isdigit() and 1990 <= int(word) <= 2025:
                    year = int(word)
                    break

            conn.execute("""INSERT OR REPLACE INTO articles
                (file_path, file_name, title, year, file_size, processed_at, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (str(file_path), file_path.name, title, year,
                 stat.st_size, datetime.now(), "imported"))

            if i % 10 == 0:
                print(f"Processed {i}/{len(files)} files")

        except Exception as e:
            print(f"Error processing {file_path.name}: {e}")

    conn.commit()

    # Summary
    cursor = conn.execute("SELECT COUNT(*) FROM articles")
    total = cursor.fetchone()[0]

    cursor = conn.execute("SELECT COUNT(*) FROM articles WHERE year >= 2020")
    recent = cursor.fetchone()[0]

    print(f"\nImport Summary:")
    print(f"Total articles: {total}")
    print(f"Recent (2020+): {recent}")
    print(f"Database: research_articles.db")

    conn.close()

if __name__ == "__main__":
    scan_library()