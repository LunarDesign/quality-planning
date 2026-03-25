#!/usr/bin/env python3
"""
Quality Improvement Project - Evidence Reporter
Generate structured reports for different sections of the QI project
"""

import json
from datetime import datetime
from typing import Dict, List, Tuple
from research_manager import ResearchArticleDB, ArticleAnalyzer

class EvidenceReporter:
    """Generate reports for specific QI project sections"""

    def __init__(self):
        self.db = ResearchArticleDB()
        self.analyzer = ArticleAnalyzer()

    def generate_problem_identification_report(self) -> str:
        """Generate report for Problem Identification section"""
        evidence = self.db.get_evidence_by_category("problem_identification")
        articles = self.db.search_articles(category="problem_identification")

        report = []
        report.append("PROBLEM IDENTIFICATION & CLINICAL SIGNIFICANCE")
        report.append("=" * 50)
        report.append("")

        if not evidence and not articles:
            report.append("⚠️  No evidence found for problem identification.")
            report.append("   Recommendation: Add articles that identify clinical problems affecting patient outcomes.")
            return "\n".join(report)

        report.append(f"Evidence Sources: {len(set([e['title'] for e in evidence]))}")
        report.append(f"Total Evidence Items: {len(evidence)}")
        report.append("")

        # Group by article
        by_article = {}
        for item in evidence:
            title = item['title']
            if title not in by_article:
                by_article[title] = []
            by_article[title].append(item)

        for article_title, items in by_article.items():
            report.append(f"📄 {article_title}")
            for item in items:
                report.append(f"   • {item['content'][:200]}...")
                if item['notes']:
                    report.append(f"     Notes: {item['notes']}")
            report.append("")

        return "\n".join(report)

    def generate_evidence_summary_report(self) -> str:
        """Generate comprehensive evidence summary"""
        report = []
        report.append("EVIDENCE-BASED PRACTICE SUMMARY")
        report.append("=" * 40)
        report.append("")

        # Get recent articles (within 5 years)
        current_year = datetime.now().year
        recent_articles = self.db.search_articles(year_range=(current_year - 5, current_year))

        report.append(f"Recent Articles (Last 5 Years): {len(recent_articles)}")

        if len(recent_articles) < 3:
            report.append("⚠️  WARNING: Need 3-5 peer-reviewed articles within last 5 years")
        report.append("")

        # Articles by year
        year_counts = {}
        for article in recent_articles:
            year = article['year']
            year_counts[year] = year_counts.get(year, 0) + 1

        report.append("Articles by Year:")
        for year in sorted(year_counts.keys(), reverse=True):
            report.append(f"  {year}: {year_counts[year]} articles")
        report.append("")

        # High relevance articles
        high_relevance = [a for a in recent_articles if a['relevance_score'] >= 4]
        report.append(f"High Relevance Articles (Score 4-5): {len(high_relevance)}")
        for article in high_relevance:
            report.append(f"  • {article['title']} ({article['year']}) - Score: {article['relevance_score']}")
        report.append("")

        return "\n".join(report)

    def generate_methodology_report(self) -> str:
        """Generate QI methodology application report"""
        evidence = self.db.get_evidence_by_category("qi_methodology")

        report = []
        report.append("QUALITY IMPROVEMENT METHODOLOGY APPLICATION")
        report.append("=" * 50)
        report.append("")

        if not evidence:
            report.append("⚠️  No QI methodology evidence found.")
            report.append("   Recommendation: Add articles about PDSA, Lean, Six Sigma, or other QI models.")
            return "\n".join(report)

        # Look for specific methodologies
        methodologies = {
            "pdsa": [],
            "lean": [],
            "six sigma": [],
            "plan-do-study-act": [],
            "kaizen": [],
            "root cause": []
        }

        for item in evidence:
            content_lower = item['content'].lower()
            for method in methodologies.keys():
                if method in content_lower:
                    methodologies[method].append(item)

        report.append("Methodology Evidence Found:")
        for method, items in methodologies.items():
            if items:
                report.append(f"\n{method.upper()}:")
                for item in items:
                    report.append(f"  • Source: {item['title']}")
                    report.append(f"    Evidence: {item['content'][:150]}...")

        return "\n".join(report)

    def generate_implementation_plan_report(self) -> str:
        """Generate implementation planning evidence report"""
        evidence = self.db.get_evidence_by_category("implementation_planning")

        report = []
        report.append("IMPLEMENTATION PLAN & PATIENT OUTCOMES")
        report.append("=" * 45)
        report.append("")

        if not evidence:
            report.append("⚠️  No implementation planning evidence found.")
            report.append("   Recommendation: Add articles about change management and implementation strategies.")
            return "\n".join(report)

        # Categorize implementation evidence
        categories = {
            "Change Management": ["change management", "stakeholder engagement", "resistance"],
            "Pilot Programs": ["pilot", "pilot program", "trial implementation"],
            "Outcome Measures": ["outcome measures", "kpi", "metrics", "evaluation"],
            "Sustainability": ["sustainability", "long-term", "maintaining change"]
        }

        for category, keywords in categories.items():
            relevant_evidence = []
            for item in evidence:
                content_lower = item['content'].lower()
                if any(keyword in content_lower for keyword in keywords):
                    relevant_evidence.append(item)

            if relevant_evidence:
                report.append(f"{category}:")
                for item in relevant_evidence:
                    report.append(f"  • {item['content'][:200]}...")
                    report.append(f"    Source: {item['title']}")
                report.append("")

        return "\n".join(report)

    def generate_communication_flow_report(self) -> str:
        """Generate communication and organizational flow report"""
        evidence = self.db.get_evidence_by_category("communication_flow")

        report = []
        report.append("COMMUNICATION & ORGANIZATIONAL FLOW")
        report.append("=" * 40)
        report.append("")

        if not evidence:
            report.append("⚠️  No communication flow evidence found.")
            report.append("   Recommendation: Add articles about organizational communication and team collaboration.")
            return "\n".join(report)

        # Communication types
        comm_types = {
            "Leadership Communication": ["leadership", "management", "executive"],
            "Interdisciplinary Teams": ["interdisciplinary", "multidisciplinary", "team", "collaboration"],
            "Staff Communication": ["staff", "nursing", "frontline", "bedside"],
            "Patient Communication": ["patient", "family", "disclosure"]
        }

        for comm_type, keywords in comm_types.items():
            relevant_evidence = []
            for item in evidence:
                content_lower = item['content'].lower()
                if any(keyword in content_lower for keyword in keywords):
                    relevant_evidence.append(item)

            if relevant_evidence:
                report.append(f"{comm_type}:")
                for item in relevant_evidence:
                    report.append(f"  • {item['content'][:200]}...")
                report.append("")

        return "\n".join(report)

    def generate_global_perspective_report(self) -> str:
        """Generate global perspective and international application report"""
        evidence = self.db.get_evidence_by_category("global_perspective")

        report = []
        report.append("GLOBAL PERSPECTIVE & INTERNATIONAL APPLICATION")
        report.append("=" * 50)
        report.append("")

        if not evidence:
            report.append("⚠️  No global perspective evidence found.")
            report.append("   Recommendation: Add articles about international healthcare QI initiatives.")
            return "\n".join(report)

        # Look for country/region mentions
        regions = {
            "Developing Countries": ["developing", "low-income", "resource-limited"],
            "European Models": ["europe", "uk", "germany", "scandinav"],
            "Asian Approaches": ["japan", "korea", "singapore", "hong kong"],
            "WHO Initiatives": ["who", "world health organization", "global health"]
        }

        for region, keywords in regions.items():
            relevant_evidence = []
            for item in evidence:
                content_lower = item['content'].lower()
                if any(keyword in content_lower for keyword in keywords):
                    relevant_evidence.append(item)

            if relevant_evidence:
                report.append(f"{region}:")
                for item in relevant_evidence:
                    report.append(f"  • {item['content'][:200]}...")
                    report.append(f"    Source: {item['title']}")
                report.append("")

        return "\n".join(report)

    def generate_complete_project_report(self) -> str:
        """Generate complete project report for all sections"""
        report = []
        report.append("QUALITY IMPROVEMENT PROJECT - COMPLETE EVIDENCE REPORT")
        report.append("=" * 60)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        sections = [
            ("Problem Identification", self.generate_problem_identification_report),
            ("Evidence Summary", self.generate_evidence_summary_report),
            ("QI Methodology", self.generate_methodology_report),
            ("Implementation Planning", self.generate_implementation_plan_report),
            ("Communication Flow", self.generate_communication_flow_report),
            ("Global Perspective", self.generate_global_perspective_report)
        ]

        for section_name, generator_func in sections:
            report.append(f"\n{section_name.upper()}")
            report.append("-" * len(section_name))
            report.append(generator_func())
            report.append("\n" + "="*60 + "\n")

        # Project checklist
        report.append("PROJECT COMPLETION CHECKLIST")
        report.append("=" * 30)

        # Check requirements
        all_articles = self.db.search_articles()
        recent_articles = self.db.search_articles(year_range=(datetime.now().year - 5, datetime.now().year))

        checklist = [
            (f"✓" if len(recent_articles) >= 3 else "✗", f"3-5 peer-reviewed articles within 5 years ({len(recent_articles)} found)"),
            (f"✓" if self.db.get_evidence_by_category("problem_identification") else "✗", "Problem identification evidence"),
            (f"✓" if self.db.get_evidence_by_category("qi_methodology") else "✗", "QI methodology application"),
            (f"✓" if self.db.get_evidence_by_category("implementation_planning") else "✗", "Implementation planning evidence"),
            (f"✓" if self.db.get_evidence_by_category("communication_flow") else "✗", "Communication flow evidence"),
            (f"✓" if self.db.get_evidence_by_category("global_perspective") else "✗", "Global perspective evidence"),
        ]

        for status, item in checklist:
            report.append(f"{status} {item}")

        return "\n".join(report)

    def save_report_to_file(self, report_content: str, filename: str = None):
        """Save report to file"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"qi_evidence_report_{timestamp}.txt"

        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report_content)

        return filename


def main():
    """Command line interface for evidence reporter"""
    import argparse

    parser = argparse.ArgumentParser(description='Generate QI Project Evidence Reports')
    parser.add_argument('--section', choices=['problem', 'evidence', 'methodology',
                                            'implementation', 'communication', 'global', 'complete'],
                       help='Generate report for specific section')
    parser.add_argument('--save', action='store_true', help='Save report to file')
    parser.add_argument('--filename', help='Custom filename for saved report')

    args = parser.parse_args()

    reporter = EvidenceReporter()

    try:
        if args.section == 'problem':
            report = reporter.generate_problem_identification_report()
        elif args.section == 'evidence':
            report = reporter.generate_evidence_summary_report()
        elif args.section == 'methodology':
            report = reporter.generate_methodology_report()
        elif args.section == 'implementation':
            report = reporter.generate_implementation_plan_report()
        elif args.section == 'communication':
            report = reporter.generate_communication_flow_report()
        elif args.section == 'global':
            report = reporter.generate_global_perspective_report()
        else:
            report = reporter.generate_complete_project_report()

        print(report)

        if args.save:
            filename = reporter.save_report_to_file(report, args.filename)
            print(f"\nReport saved to: {filename}")

    finally:
        reporter.db.close()


if __name__ == "__main__":
    main()