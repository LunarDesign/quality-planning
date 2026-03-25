#!/usr/bin/env python3
"""
Quality Improvement Project - Interactive Interface
User-friendly interface for managing research articles and generating project reports
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
from research_manager import ResearchArticleDB, ArticleAnalyzer
from typing import Dict, List

class QIInterface:
    def __init__(self):
        self.db = ResearchArticleDB()
        self.analyzer = ArticleAnalyzer()

    def show_menu(self):
        """Display main menu options"""
        print("\n" + "="*60)
        print("  QUALITY IMPROVEMENT PROJECT - RESEARCH MANAGER")
        print("="*60)
        print("1. Add New Article")
        print("2. Search Articles")
        print("3. View Evidence by Category")
        print("4. Generate Project Report")
        print("5. Article Summary")
        print("6. Batch Import from Library")
        print("7. Run QI Validation")
        print("8. Audit Report")
        print("9. Manual Review")
        print("10. Library Monitor")
        print("11. Test Integration")
        print("12. Show Categories")
        print("13. Export Data")
        print("14. Exit")
        print("="*60)

    def add_article_interactive(self):
        """Interactive article addition"""
        print("\n--- Adding New Article ---")

        title = input("Title: ").strip()
        if not title:
            print("Title is required!")
            return

        authors = input("Authors (optional): ").strip()
        journal = input("Journal (optional): ").strip()
        year = input("Year (optional): ").strip()
        category = input(f"Category {self.analyzer.QI_CATEGORIES} (optional): ").strip()

        # Handle year input
        try:
            year = int(year) if year else None
        except ValueError:
            year = None

        # Get text content
        print("\nArticle text input options:")
        print("1. Type/paste text directly")
        print("2. Load from file")
        choice = input("Choose option (1 or 2): ").strip()

        full_text = ""
        file_path = ""

        if choice == "1":
            print("Enter article text (press Ctrl+Z then Enter on Windows, or Ctrl+D on Unix when done):")
            lines = []
            try:
                while True:
                    line = input()
                    lines.append(line)
            except EOFError:
                full_text = "\n".join(lines)
        elif choice == "2":
            file_path = input("File path: ").strip()
            if os.path.exists(file_path):
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        full_text = f.read()
                except Exception as e:
                    print(f"Error reading file: {e}")
                    return
            else:
                print("File not found!")
                return

        # Create article data
        article_data = {
            'title': title,
            'authors': authors,
            'journal': journal,
            'year': year,
            'category': category or 'general',
            'file_path': file_path,
            'full_text': full_text
        }

        # Analyze if text provided
        if full_text:
            analysis = self.analyzer.analyze_text(full_text)
            article_data['keywords'] = ', '.join([kw for kws in analysis['keywords_found'].values() for kw in kws])
            article_data['methodology'] = ', '.join(analysis['methodology_indicators'])

            # Auto-suggest category
            if category == 'general' and analysis['categories']:
                suggested = analysis['categories'][0]
                confirm = input(f"Suggested category: {suggested}. Use this? (y/n): ").strip().lower()
                if confirm == 'y':
                    article_data['category'] = suggested

        # Add article
        article_id = self.db.add_article(article_data)
        print(f"\nArticle added successfully with ID: {article_id}")

        # Extract evidence
        if full_text:
            evidence_list = self.analyzer.extract_evidence(full_text, article_id)
            for evidence in evidence_list:
                self.db.add_evidence(article_id, evidence)
            print(f"Extracted {len(evidence_list)} evidence items")

        # Rate relevance
        try:
            score = int(input("Rate relevance to your project (1-5): ").strip())
            if 1 <= score <= 5:
                self.db.update_relevance_score(article_id, score)
        except ValueError:
            pass

    def search_articles_interactive(self):
        """Interactive article search"""
        print("\n--- Search Articles ---")

        query = input("Search query (keywords in title/abstract/text): ").strip()
        category = input(f"Category filter {self.analyzer.QI_CATEGORIES} (optional): ").strip()

        year_start = input("Year range start (optional): ").strip()
        year_end = input("Year range end (optional): ").strip()

        year_range = None
        if year_start and year_end:
            try:
                year_range = (int(year_start), int(year_end))
            except ValueError:
                print("Invalid year range, ignoring...")

        results = self.db.search_articles(
            query=query,
            category=category or "",
            year_range=year_range
        )

        if not results:
            print("No articles found matching your criteria.")
            return

        print(f"\nFound {len(results)} articles:")
        print("-" * 80)

        for i, article in enumerate(results, 1):
            print(f"{i}. [{article['id']}] {article['title']}")
            print(f"   Authors: {article['authors'] or 'Unknown'}")
            print(f"   Year: {article['year']} | Category: {article['category']} | Score: {article['relevance_score']}")
            if article['abstract']:
                print(f"   Abstract: {article['abstract'][:150]}...")
            print()

        # Option to view detailed info
        try:
            choice = input("Enter article number for details (or press Enter to continue): ").strip()
            if choice:
                idx = int(choice) - 1
                if 0 <= idx < len(results):
                    self.show_article_details(results[idx]['id'])
        except ValueError:
            pass

    def show_evidence_by_category(self):
        """Show evidence organized by QI categories"""
        print("\n--- Evidence by Category ---")
        print("Available categories:")
        for i, cat in enumerate(self.analyzer.QI_CATEGORIES, 1):
            print(f"{i}. {cat}")

        try:
            choice = int(input("\nSelect category number: ").strip())
            if 1 <= choice <= len(self.analyzer.QI_CATEGORIES):
                category = self.analyzer.QI_CATEGORIES[choice - 1]
                evidence = self.db.get_evidence_by_category(category)

                if not evidence:
                    print(f"No evidence found for category: {category}")
                    return

                print(f"\n--- Evidence for {category.upper()} ---")
                print(f"Found {len(evidence)} evidence items:")
                print("-" * 80)

                for item in evidence:
                    print(f"Source: {item['title']} ({item['year']})")
                    print(f"Authors: {item['authors']}")
                    print(f"Content: {item['content'][:300]}...")
                    print(f"Strength: {item['strength']} | Reference: {item['page_reference']}")
                    print(f"Notes: {item['notes']}")
                    print("-" * 40)

        except (ValueError, IndexError):
            print("Invalid selection.")

    def generate_project_report(self):
        """Generate comprehensive project report"""
        print("\n--- Generating Project Report ---")

        # Get all articles
        all_articles = self.db.search_articles()

        if not all_articles:
            print("No articles found. Add some articles first!")
            return

        report = {
            "summary": {},
            "categories": {},
            "evidence_by_category": {},
            "recommendations": []
        }

        # Summary stats
        report["summary"] = {
            "total_articles": len(all_articles),
            "articles_by_year": {},
            "articles_by_category": {},
            "average_relevance": 0
        }

        # Calculate stats
        years = [a['year'] for a in all_articles if a['year']]
        categories = [a['category'] for a in all_articles if a['category']]
        scores = [a['relevance_score'] for a in all_articles if a['relevance_score']]

        for year in years:
            report["summary"]["articles_by_year"][year] = report["summary"]["articles_by_year"].get(year, 0) + 1

        for cat in categories:
            report["summary"]["articles_by_category"][cat] = report["summary"]["articles_by_category"].get(cat, 0) + 1

        if scores:
            report["summary"]["average_relevance"] = sum(scores) / len(scores)

        # Evidence by category
        for category in self.analyzer.QI_CATEGORIES:
            evidence = self.db.get_evidence_by_category(category)
            if evidence:
                report["evidence_by_category"][category] = len(evidence)

        # Generate recommendations
        if report["summary"]["total_articles"] < 3:
            report["recommendations"].append("Add more articles - you need 3-5 peer-reviewed sources")

        if not report["evidence_by_category"].get("evidence_based_practice"):
            report["recommendations"].append("Need more evidence-based practice articles")

        if not report["evidence_by_category"].get("qi_methodology"):
            report["recommendations"].append("Add articles about QI methodologies (PDSA, Lean, etc.)")

        # Print report
        self.print_report(report)

        # Save to file
        save = input("\nSave report to file? (y/n): ").strip().lower()
        if save == 'y':
            filename = f"qi_project_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w') as f:
                json.dump(report, f, indent=2)
            print(f"Report saved to {filename}")

    def print_report(self, report: Dict):
        """Print formatted project report"""
        print("\n" + "="*60)
        print("        QUALITY IMPROVEMENT PROJECT REPORT")
        print("="*60)

        print(f"\nSUMMARY:")
        print(f"Total Articles: {report['summary']['total_articles']}")
        print(f"Average Relevance Score: {report['summary']['average_relevance']:.1f}/5")

        print(f"\nARTICLES BY YEAR:")
        for year, count in sorted(report['summary']['articles_by_year'].items()):
            print(f"  {year}: {count} articles")

        print(f"\nARTICLES BY CATEGORY:")
        for cat, count in report['summary']['articles_by_category'].items():
            print(f"  {cat}: {count} articles")

        print(f"\nEVIDENCE COVERAGE:")
        for category in self.analyzer.QI_CATEGORIES:
            count = report['evidence_by_category'].get(category, 0)
            status = "✓" if count > 0 else "✗"
            print(f"  {status} {category}: {count} evidence items")

        if report['recommendations']:
            print(f"\nRECOMMENDATIONS:")
            for rec in report['recommendations']:
                print(f"  • {rec}")

    def show_article_details(self, article_id: int):
        """Show detailed article information"""
        article = self.db.get_article_summary(article_id)

        print(f"\n--- Article Details (ID: {article_id}) ---")
        print(f"Title: {article['title']}")
        print(f"Authors: {article['authors']}")
        print(f"Journal: {article['journal']}")
        print(f"Year: {article['year']}")
        print(f"Category: {article['category']}")
        print(f"Relevance Score: {article['relevance_score']}/5")
        print(f"Keywords: {article['keywords']}")
        print(f"Methodology: {article['methodology']}")

        if article['abstract']:
            print(f"\nAbstract:\n{article['abstract']}")

        if article['evidence']:
            print(f"\nEvidence Items ({len(article['evidence'])}):")
            for i, evidence in enumerate(article['evidence'], 1):
                print(f"{i}. [{evidence['relevance_category']}] {evidence['content'][:100]}...")

    def show_categories(self):
        """Show available QI categories and their descriptions"""
        print("\n--- Quality Improvement Categories ---")
        descriptions = {
            "problem_identification": "Clinical problems affecting patient outcomes",
            "root_cause_analysis": "Methods for identifying underlying causes",
            "evidence_based_practice": "Research supporting best practices",
            "qi_methodology": "Quality improvement models (PDSA, Lean, etc.)",
            "implementation_planning": "Strategies for implementing change",
            "communication_flow": "Organizational communication pathways",
            "global_perspective": "International applications and comparisons",
            "patient_outcomes": "Measures of patient care effectiveness",
            "safety_measures": "Patient safety and harm reduction strategies"
        }

        for i, category in enumerate(self.analyzer.QI_CATEGORIES, 1):
            print(f"{i:2d}. {category:25s} - {descriptions[category]}")

    def batch_import_library(self):
        """Batch import from library folder"""
        print("\n--- Batch Import from Library ---")

        library_path = input("Library folder path (default: 'library'): ").strip() or "library"

        if not os.path.exists(library_path):
            print(f"Library folder not found: {library_path}")
            return

        try:
            from library_importer import LibraryImporter

            print("Starting batch import...")
            importer = LibraryImporter("research_articles.db", library_path)

            def progress_callback(current, total):
                progress = (current / total) * 100
                print(f"Progress: {current}/{total} ({progress:.1f}%)")

            report = importer.batch_import(parallel=False, progress_callback=progress_callback)

            print(f"\n--- Import Complete ---")
            print(f"Total Files: {report.total_files}")
            print(f"Successful: {report.successful_imports}")
            print(f"Failed: {report.failed_imports}")
            print(f"Skipped: {report.skipped_files}")
            print(f"Average Confidence: {report.average_confidence:.3f}")
            print(f"Evidence Extracted: {report.total_evidence_extracted}")

            importer.close()

        except ImportError:
            print("Library importer not available")
        except Exception as e:
            print(f"Import error: {e}")

    def run_qi_validation(self):
        """Run QI project validation"""
        print("\n--- QI Project Validation ---")

        try:
            from qi_validator import QIValidator

            print("Running comprehensive QI project validation...")
            validator = QIValidator()
            assessment = validator.validate_qi_project()

            print(f"\n--- QI Validation Results ---")
            print(f"Compliance: {assessment.compliance_percentage:.1f}%")
            print(f"Requirements Met: {assessment.requirements_met}/{assessment.requirements_total}")
            print(f"Total Score: {assessment.total_score:.1f}/{assessment.max_possible_score}")

            if assessment.compliance_percentage >= 80:
                grade = "EXCELLENT ✓✓✓"
            elif assessment.compliance_percentage >= 70:
                grade = "GOOD ✓✓"
            elif assessment.compliance_percentage >= 60:
                grade = "SATISFACTORY ✓"
            else:
                grade = "NEEDS IMPROVEMENT ⚠️"

            print(f"Grade: {grade}")

            if assessment.critical_gaps:
                print(f"\nCritical Issues:")
                for gap in assessment.critical_gaps[:5]:
                    print(f"  ❌ {gap}")

            if assessment.recommendations:
                print(f"\nRecommendations:")
                for rec in assessment.recommendations[:5]:
                    print(f"  📝 {rec}")

            # Generate report option
            save_report = input("\nSave detailed report to file? (y/n): ").strip().lower()
            if save_report == 'y':
                report_content = validator.generate_qi_compliance_report(assessment)
                filename = f"qi_validation_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(report_content)
                print(f"Report saved to: {filename}")

            validator.close()

        except ImportError:
            print("QI validator not available")
        except Exception as e:
            print(f"Validation error: {e}")

    def show_audit_report(self):
        """Show audit and integrity report"""
        print("\n--- Audit & Integrity Report ---")

        try:
            audit_report = self.db.get_audit_report()
            print(audit_report)
        except Exception as e:
            print(f"Error generating audit report: {e}")

    def manual_review_interface(self):
        """Manual review interface"""
        print("\n--- Manual Review System ---")

        try:
            from manual_review import ManualReviewSystem

            review_system = ManualReviewSystem()

            print("1. Show review queue")
            print("2. Show high bias items")
            print("3. Show low confidence evidence")
            print("4. Review specific article")

            choice = input("Select option (1-4): ").strip()

            if choice == '1':
                items = review_system.get_review_queue()
                print(f"Review Queue ({len(items)} items):")
                for item in items[:10]:
                    print(f"  {item['item_type']} ID {item['item_id']}: {item['review_reason']}")

            elif choice == '2':
                items = review_system.get_high_bias_items()
                print(f"High Bias Items ({len(items)} items):")
                for item in items[:10]:
                    print(f"  {item['bias_type']} in {item['title'] or 'Evidence'}")

            elif choice == '3':
                items = review_system.get_low_confidence_evidence()
                print(f"Low Confidence Evidence ({len(items)} items):")
                for item in items[:10]:
                    print(f"  Score {item['confidence_score']:.2f}: {item['content'][:100]}...")

            elif choice == '4':
                try:
                    article_id = int(input("Enter Article ID: ").strip())
                    results = review_system.review_article(article_id)
                    print(f"Review completed for article {article_id}")
                except ValueError:
                    print("Invalid Article ID")

            review_system.close()

        except ImportError:
            print("Manual review system not available")
        except Exception as e:
            print(f"Review system error: {e}")

    def library_monitor_interface(self):
        """Library monitoring interface"""
        print("\n--- Library Monitor ---")

        try:
            from library_monitor import LibraryMonitor

            monitor = LibraryMonitor()

            print("1. Start monitoring")
            print("2. Check monitor status")
            print("3. Force rescan")
            print("4. Show recent events")

            choice = input("Select option (1-4): ").strip()

            if choice == '1':
                success = monitor.start_monitoring()
                if success:
                    print("Monitoring started. Press Enter to stop...")
                    input()
                    monitor.stop_monitoring()
                else:
                    print("Failed to start monitoring")

            elif choice == '2':
                status = monitor.get_status()
                print(f"Status: {'Running' if status['is_running'] else 'Stopped'}")
                print(f"Files Tracked: {status['files_tracked']}")
                print(f"Pending Changes: {status['pending_changes']}")
                print(f"Total Processed: {status['total_processed']}")

            elif choice == '3':
                monitor.force_rescan()
                print("Library rescan completed")

            elif choice == '4':
                hours = int(input("Hours back (default 24): ").strip() or "24")
                events = monitor.get_recent_events(hours)
                print(f"Recent Events ({len(events)} events):")
                for event in events[:10]:
                    print(f"  {event['timestamp']}: {event['event_type']} - {Path(event['file_path']).name}")

            monitor.close()

        except ImportError:
            print("Library monitor not available")
        except Exception as e:
            print(f"Monitor error: {e}")

    def test_integration(self):
        """Test library integration"""
        print("\n--- Testing Library Integration ---")

        try:
            from test_library_integration import LibraryIntegrationTester

            print("Running integration tests...")
            tester = LibraryIntegrationTester()
            report = tester.run_comprehensive_test()

            tester.print_test_report(report)

            # Save test report option
            save_report = input("\nSave test report to file? (y/n): ").strip().lower()
            if save_report == 'y':
                filename = f"integration_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(report, f, indent=2, default=str)
                print(f"Test report saved to: {filename}")

        except ImportError:
            print("Integration tester not available")
        except Exception as e:
            print(f"Integration test error: {e}")

    def run(self):
        """Main interface loop"""
        print("Quality Improvement Project Research Manager")
        print("This system will help you organize and analyze research articles for your QI project.")

        while True:
            try:
                self.show_menu()
                choice = input("\nSelect option (1-9): ").strip()

                if choice == '1':
                    self.add_article_interactive()
                elif choice == '2':
                    self.search_articles_interactive()
                elif choice == '3':
                    self.show_evidence_by_category()
                elif choice == '4':
                    self.generate_project_report()
                elif choice == '5':
                    try:
                        article_id = int(input("Enter Article ID: ").strip())
                        self.show_article_details(article_id)
                    except ValueError:
                        print("Invalid Article ID")
                elif choice == '6':
                    self.batch_import_library()
                elif choice == '7':
                    self.run_qi_validation()
                elif choice == '8':
                    self.show_audit_report()
                elif choice == '9':
                    self.manual_review_interface()
                elif choice == '10':
                    self.library_monitor_interface()
                elif choice == '11':
                    self.test_integration()
                elif choice == '12':
                    self.show_categories()
                elif choice == '13':
                    print("Export feature - coming soon!")
                elif choice == '14':
                    print("Goodbye!")
                    break
                else:
                    print("Invalid option. Please choose 1-14.")

                input("\nPress Enter to continue...")

            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"\nError: {e}")
                print("Please try again.")

if __name__ == "__main__":
    from datetime import datetime
    interface = QIInterface()
    try:
        interface.run()
    finally:
        interface.db.close()