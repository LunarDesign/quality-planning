# Quality Improvement Project Research Manager

A local research article management system designed specifically for nursing Quality Improvement projects. This system helps organize, analyze, and retrieve evidence from research articles with comprehensive audit trails to ensure data integrity and minimize misinformation.

## 🔒 Integrity & Audit Features

- **Comprehensive Audit Trail**: Every operation is logged with timestamps and data hashes
- **Bias Detection**: Automatic flagging of potential bias in articles and evidence
- **Confidence Scoring**: All extracted evidence receives confidence ratings (very_low to very_high)
- **Data Integrity Validation**: Automatic checks for missing data, OCR errors, and inconsistencies
- **Source Verification**: DOI tracking and citation validation
- **Manual Review System**: Human oversight for all automated analysis
- **Error Correction Workflows**: Structured process for fixing identified issues

## Core Features

- **Article Management**: Store and organize research articles with metadata
- **Intelligent Analysis**: Automatically categorize articles by QI domains
- **Evidence Extraction**: Extract relevant evidence snippets from articles
- **Search & Retrieval**: Find articles and evidence by keywords, categories, and criteria
- **Project Reports**: Generate structured reports for each QI project section
- **Local Storage**: All data stays on your local machine using SQLite database

## Quick Start

### 1. Interactive Interface (Recommended for beginners)
```bash
python qi_interface.py
```

This launches a user-friendly menu system where you can:
- Add articles by typing or loading from files
- Search through your article collection
- View evidence by QI categories
- Generate project reports
- Export data for your presentation

### 2. Command Line Interface (For advanced users)
```bash
# Add an article
python research_manager.py add --title "Patient Safety in ICU" --authors "Smith, J." --year 2023 --text "article content here"

# Search articles
python research_manager.py search --query "patient safety" --category "problem_identification"

# View evidence by category
python research_manager.py evidence --category "qi_methodology"
```

### 3. Generate Project Reports
```bash
# Generate complete project report
python evidence_reporter.py --section complete --save

# Generate specific section reports
python evidence_reporter.py --section methodology --save
```

### 4. Audit and Review System
```bash
# Run integrity audit on all data
python audit_system.py --full-audit --save-report

# Review specific article for bias and integrity issues
python manual_review.py --review-article 1

# Check items requiring manual review
python manual_review.py --review-queue

# View low confidence evidence needing review
python manual_review.py --low-confidence
```

## QI Project Categories

The system automatically organizes evidence into these QI project categories:

1. **problem_identification** - Clinical problems affecting patient outcomes
2. **root_cause_analysis** - Methods for identifying underlying causes
3. **evidence_based_practice** - Research supporting best practices
4. **qi_methodology** - Quality improvement models (PDSA, Lean, etc.)
5. **implementation_planning** - Strategies for implementing change
6. **communication_flow** - Organizational communication pathways
7. **global_perspective** - International applications and comparisons
8. **patient_outcomes** - Measures of patient care effectiveness
9. **safety_measures** - Patient safety and harm reduction strategies

## Project Requirements Tracking

The system helps you meet these QI project requirements:

- ✅ **3-5 peer-reviewed articles within last 5 years**
- ✅ **Problem identification with patient outcome impact**
- ✅ **Root cause analysis evidence**
- ✅ **Quality improvement methodology application**
- ✅ **Implementation planning with change management**
- ✅ **Communication flow documentation**
- ✅ **Global perspective and international comparison**

## File Structure

**Core System:**
- `research_manager.py` - Core database and analysis engine with audit integration
- `qi_interface.py` - Interactive user interface
- `evidence_reporter.py` - Report generation system

**Audit & Integrity System:**
- `audit_system.py` - Comprehensive audit trail, bias detection, and validation
- `manual_review.py` - Human review interface for corrections and overrides

**Data:**
- `research_articles.db` - SQLite database (created automatically)
- Multiple audit tables for integrity tracking

## Example Workflow

1. **Start with the interactive interface**:
   ```bash
   python qi_interface.py
   ```

2. **Add your first article**:
   - Choose option 1 (Add New Article)
   - Enter article details
   - Paste or load article text
   - System automatically extracts evidence and suggests categories

3. **Search and organize**:
   - Use option 2 to search by keywords
   - Use option 3 to view evidence by QI categories
   - Rate article relevance (1-5 scale)

4. **Review audit warnings**:
   - System automatically flags potential bias and integrity issues
   - Review high-priority warnings immediately
   - Use manual review system for detailed corrections

5. **Generate reports**:
   - Use option 4 to generate comprehensive project reports
   - Check completion status for each QI section
   - Run audit reports to ensure data quality
   - Export data for your poster presentation

## Tips for Academic Integrity

1. **Start early**: Add articles as you find them
2. **Review audit warnings**: Address bias flags and integrity issues immediately
3. **Verify sources**: Ensure all articles have proper citations and DOIs when available
4. **Monitor confidence scores**: Focus on high-confidence evidence for your project
5. **Use manual review**: Human oversight is essential for academic quality
6. **Rate relevance**: Use the 1-5 scoring to prioritize articles
7. **Extract key evidence**: The system helps identify relevant passages
8. **Review categories**: Ensure you have evidence for all QI domains
9. **Generate audit reports**: Regularly check data quality before using evidence
10. **Document corrections**: All manual reviews are logged for transparency

## Data Privacy

- All data is stored locally on your computer
- No internet connection required for core functionality
- Your research remains completely private
- Database file can be backed up easily

## Support

This system is designed to be self-contained and user-friendly. The interactive interface provides guidance and help throughout your research process.

For the best experience, start with the interactive interface (`python qi_interface.py`) and explore the features step by step.