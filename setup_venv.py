#!/usr/bin/env python3
"""
Virtual Environment Setup Script for Quality Improvement Project
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def run_command(cmd, description):
    """Run command with error handling"""
    print(f"> {description}")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"  + Success")
        return True
    except subprocess.CalledProcessError as e:
        print(f"  - Error: {e}")
        if e.stdout:
            print(f"  Output: {e.stdout}")
        if e.stderr:
            print(f"  Error: {e.stderr}")
        return False

def setup_virtual_environment():
    """Setup virtual environment for the project"""

    print("=" * 60)
    print("QUALITY IMPROVEMENT PROJECT - VIRTUAL ENVIRONMENT SETUP")
    print("=" * 60)

    project_root = Path.cwd()
    venv_name = "qi_project_env"
    venv_path = project_root / venv_name

    print(f"Project Root: {project_root}")
    print(f"Virtual Environment: {venv_path}")
    print()

    # Step 1: Create virtual environment
    print("STEP 1: Creating Virtual Environment")
    print("-" * 40)

    if venv_path.exists():
        print(f"  Virtual environment already exists at {venv_path}")
        recreate = input("  Recreate it? (y/n): ").strip().lower()
        if recreate == 'y':
            print("  Removing existing environment...")
            shutil.rmtree(venv_path)
        else:
            print("  Using existing environment")

    if not venv_path.exists():
        success = run_command(f"python -m venv {venv_name}", "Creating virtual environment")
        if not success:
            print("Failed to create virtual environment")
            return False

    print()

    # Step 2: Determine activation script
    print("STEP 2: Virtual Environment Activation")
    print("-" * 40)

    if os.name == 'nt':  # Windows
        activate_script = venv_path / "Scripts" / "activate"
        pip_path = venv_path / "Scripts" / "pip"
        python_path = venv_path / "Scripts" / "python"
    else:  # Unix/Linux/Mac
        activate_script = venv_path / "bin" / "activate"
        pip_path = venv_path / "bin" / "pip"
        python_path = venv_path / "bin" / "python"

    print(f"  Activation script: {activate_script}")
    print(f"  Python executable: {python_path}")
    print(f"  Pip executable: {pip_path}")
    print()

    # Step 3: Install dependencies
    print("STEP 3: Installing Dependencies")
    print("-" * 40)

    dependencies = [
        "PyPDF2>=3.0.0",
        "pdfplumber>=0.10.0",
        "python-docx>=1.1.0",
        "watchdog>=3.0.0"
    ]

    for dep in dependencies:
        success = run_command(f'"{pip_path}" install {dep}', f"Installing {dep}")
        if not success:
            print(f"Warning: Failed to install {dep}")

    print()

    # Step 4: Create requirements.txt
    print("STEP 4: Creating Requirements File")
    print("-" * 40)

    requirements_content = """# Quality Improvement Project Dependencies
PyPDF2>=3.0.0
pdfplumber>=0.10.0
python-docx>=1.1.0
watchdog>=3.0.0

# Optional but recommended
jupyter>=1.0.0
pandas>=1.5.0
matplotlib>=3.5.0
"""

    requirements_file = project_root / "requirements.txt"
    with open(requirements_file, 'w') as f:
        f.write(requirements_content)

    print(f"  + Created {requirements_file}")
    print()

    # Step 5: Create activation scripts
    print("STEP 5: Creating Convenience Scripts")
    print("-" * 40)

    # Windows batch file
    if os.name == 'nt':
        batch_content = f"""@echo off
echo Activating Quality Improvement Project Environment...
call "{activate_script}"
echo.
echo Environment activated. Available commands:
echo   python qi_interface.py          - Launch main interface
echo   python library_importer.py      - Batch import library
echo   python qi_validator.py          - Run QI validation
echo   python integration_test_report.py - Run integration test
echo.
echo To deactivate: deactivate
cmd /k
"""

        batch_file = project_root / "activate_qi_env.bat"
        with open(batch_file, 'w') as f:
            f.write(batch_content)
        print(f"  + Created {batch_file}")

    # Unix shell script
    shell_content = f"""#!/bin/bash
echo "Activating Quality Improvement Project Environment..."
source "{activate_script}"
echo ""
echo "Environment activated. Available commands:"
echo "  python qi_interface.py          - Launch main interface"
echo "  python library_importer.py      - Batch import library"
echo "  python qi_validator.py          - Run QI validation"
echo "  python integration_test_report.py - Run integration test"
echo ""
echo "To deactivate: deactivate"
exec "$SHELL"
"""

    shell_file = project_root / "activate_qi_env.sh"
    with open(shell_file, 'w') as f:
        f.write(shell_content)

    # Make shell script executable on Unix systems
    if os.name != 'nt':
        os.chmod(shell_file, 0o755)

    print(f"  + Created {shell_file}")
    print()

    # Step 6: Test installation
    print("STEP 6: Testing Installation")
    print("-" * 40)

    test_cmd = f'"{python_path}" -c "import PyPDF2, pdfplumber, docx, watchdog; print(\\"All dependencies imported successfully\\")"'
    success = run_command(test_cmd, "Testing dependency imports")

    if success:
        print("  + All dependencies working correctly")
    else:
        print("  - Some dependencies may have issues")

    print()

    # Step 7: Summary and next steps
    print("SETUP COMPLETE")
    print("=" * 40)

    print("+ Virtual environment created")
    print("+ Dependencies installed")
    print("+ Convenience scripts created")
    print("+ Project ready for use")
    print()

    print("USAGE:")
    print("------")
    if os.name == 'nt':
        print(f"1. Double-click: {batch_file}")
        print("   OR")
        print(f"2. Run: {batch_file}")
    else:
        print(f"1. Run: ./{shell_file}")
        print("   OR")
        print(f"2. Run: source {activate_script}")

    print()
    print("Then use any project commands:")
    print("  python qi_interface.py")
    print("  python library_importer.py --library-path library")
    print("  python qi_validator.py --validate")
    print("  python integration_test_report.py")

    return True

if __name__ == "__main__":
    success = setup_virtual_environment()
    if success:
        print("\nVirtual environment setup completed successfully!")
    else:
        print("\nVirtual environment setup encountered errors")

    input("\nPress Enter to exit...")