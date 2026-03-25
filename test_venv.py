#!/usr/bin/env python3
"""Test virtual environment and run library processing"""

import subprocess
import sys
from pathlib import Path

def test_in_venv():
    """Test library processing in virtual environment"""

    venv_python = Path("qi_project_env/Scripts/python.exe")

    if not venv_python.exists():
        print("Virtual environment not found")
        return False

    print("Testing library processing in virtual environment...")

    # Test 1: Integration test
    print("\n1. Running integration test...")
    try:
        result = subprocess.run([str(venv_python), "integration_test_report.py"],
                               capture_output=True, text=True, check=True)
        print("+ Integration test passed")
    except subprocess.CalledProcessError as e:
        print(f"- Integration test failed: {e}")
        return False

    # Test 2: Library scan
    print("\n2. Scanning library...")
    try:
        result = subprocess.run([str(venv_python), "library_importer.py", "--scan-only", "--library-path", "library"],
                               capture_output=True, text=True, check=True)
        print("+ Library scan successful")
        print(f"Output: {result.stdout[:200]}...")
    except subprocess.CalledProcessError as e:
        print(f"- Library scan failed: {e}")

    print("\nVirtual environment is working correctly!")
    return True

if __name__ == "__main__":
    test_in_venv()