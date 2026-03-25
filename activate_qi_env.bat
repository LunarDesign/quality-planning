@echo off
echo Activating Quality Improvement Project Environment...
call "C:\Users\lunar\Desktop\quality_planning\qi_project_env\Scripts\activate"
echo.
echo Environment activated. Available commands:
echo   python qi_interface.py          - Launch main interface
echo   python library_importer.py      - Batch import library
echo   python qi_validator.py          - Run QI validation
echo   python integration_test_report.py - Run integration test
echo.
echo To deactivate: deactivate
cmd /k
