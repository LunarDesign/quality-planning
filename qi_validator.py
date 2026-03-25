#!/usr/bin/env python3
"""
Quality Improvement Project - QI-Specific Validation and Evidence Aggregation
Enhanced validation system specifically designed for nursing QI project requirements
"""

import re
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from collections import defaultdict, Counter
import sqlite3

from research_manager import ResearchArticleDB, ArticleAnalyzer
from audit_system import AuditManager, AuditEvent, AuditEventType

@dataclass
class QIRequirement:
    """QI project requirement definition"""
    requirement_id: str
    category: str
    description: str
    required_evidence_count: int
    min_confidence_level: float
    recency_requirement_years: int
    weight: float  # For scoring
    validation_criteria: Dict[str, Any]

@dataclass
class QIValidationResult:
    """QI validation result for single requirement"""
    requirement_id: str
    met: bool
    evidence_count: int
    average_confidence: float
    compliance_score: float
    gaps: List[str]
    recommendations: List[str]
    supporting_articles: List[int]

@dataclass
class QIProjectAssessment:
    """Complete QI project assessment"""
    total_score: float
    max_possible_score: float
    compliance_percentage: float
    requirements_met: int
    requirements_total: int
    critical_gaps: List[str]
    recommendations: List[str]
    strength_areas: List[str]
    evidence_distribution: Dict[str, int]
    confidence_distribution: Dict[str, int]
    validation_results: List[QIValidationResult]
    generated_at: datetime

class QIValidator:
    """Quality Improvement project validator and evidence aggregator"""

    # QI Project Requirements (120 points total)
    QI_REQUIREMENTS = {
        "problem_identification": QIRequirement(
            requirement_id="problem_id",
            category="Problem Identification & Clinical Significance",
            description="Clearly identifies meaningful clinical problem with patient outcome impact",
            required_evidence_count=2,
            min_confidence_level=0.7,
            recency_requirement_years=5,
            weight=20.0,
            validation_criteria={
                "patient_outcome_keywords": ["patient outcome", "clinical outcome", "patient safety", "harm", "mortality", "morbidity"],
                "significance_indicators": ["significant", "impact", "affect", "influence", "association"],
                "problem_types": ["adverse events", "complications", "errors", "falls", "infections", "pressure injuries"]
            }
        ),

        "root_cause_analysis": QIRequirement(
            requirement_id="root_cause",
            category="Root Cause Analysis",
            description="Thorough analysis of underlying causes including system factors",
            required_evidence_count=1,
            min_confidence_level=0.6,
            recency_requirement_years=10,
            weight=15.0,
            validation_criteria={
                "analysis_methods": ["root cause", "fishbone", "5 whys", "causal analysis", "systems analysis"],
                "system_factors": ["workflow", "staffing", "communication", "training", "environment"],
                "depth_indicators": ["underlying", "contributing factors", "systemic", "process"]
            }
        ),

        "evidence_based_practice": QIRequirement(
            requirement_id="ebp_support",
            category="Evidence-Based Practice Support",
            description="3-5 recent peer-reviewed articles supporting proposed change",
            required_evidence_count=3,
            min_confidence_level=0.8,
            recency_requirement_years=5,
            weight=15.0,
            validation_criteria={
                "study_types": ["randomized", "controlled", "systematic review", "meta-analysis"],
                "peer_review_indicators": ["peer-reviewed", "journal", "doi", "pubmed"],
                "evidence_strength": ["level i", "level ii", "strong evidence", "significant"]
            }
        ),

        "qi_methodology": QIRequirement(
            requirement_id="qi_method",
            category="Application of Quality Improvement Model",
            description="Clear explanation and appropriate application of QI model (PDSA, etc.)",
            required_evidence_count=2,
            min_confidence_level=0.7,
            recency_requirement_years=10,
            weight=20.0,
            validation_criteria={
                "qi_models": ["pdsa", "plan-do-study-act", "lean", "six sigma", "model for improvement"],
                "application_indicators": ["implement", "apply", "utilize", "cycle", "continuous improvement"],
                "step_indicators": ["plan", "do", "study", "act", "measure", "analyze", "improve"]
            }
        ),

        "implementation_planning": QIRequirement(
            requirement_id="implementation",
            category="Implementation Plan & Patient Outcome Impact",
            description="Clear feasible plan for implementing change with outcome impact",
            required_evidence_count=2,
            min_confidence_level=0.6,
            recency_requirement_years=7,
            weight=20.0,
            validation_criteria={
                "implementation_elements": ["implementation", "rollout", "deployment", "change management"],
                "feasibility_indicators": ["feasible", "realistic", "practical", "achievable"],
                "outcome_measures": ["outcome", "measure", "metric", "kpi", "benchmark"]
            }
        ),

        "communication_flow": QIRequirement(
            requirement_id="communication",
            category="Communication & Organizational Flow",
            description="Clear description of communication pathways for implementation",
            required_evidence_count=1,
            min_confidence_level=0.6,
            recency_requirement_years=7,
            weight=15.0,
            validation_criteria={
                "communication_types": ["communication", "stakeholder", "leadership", "team"],
                "organizational_elements": ["workflow", "hierarchy", "reporting", "coordination"],
                "pathway_indicators": ["pathway", "flow", "process", "channel"]
            }
        ),

        "global_perspective": QIRequirement(
            requirement_id="global",
            category="Global Perspective & International Application",
            description="Thoughtful comparison of QI concept application internationally",
            required_evidence_count=1,
            min_confidence_level=0.5,
            recency_requirement_years=10,
            weight=10.0,
            validation_criteria={
                "international_indicators": ["international", "global", "worldwide", "cross-cultural"],
                "country_comparisons": ["country", "nation", "healthcare system", "different countries"],
                "application_scope": ["applicable", "transferable", "adaptable", "relevant"]
            }
        ),

        "professional_presentation": QIRequirement(
            requirement_id="presentation",
            category="Professional Poster Design & Presentation",
            description="Professional, well-organized poster with correct APA format",
            required_evidence_count=0,  # Not evidence-based
            min_confidence_level=0.0,
            recency_requirement_years=0,
            weight=5.0,
            validation_criteria={}
        )
    }

    def __init__(self, db_path: str = "research_articles.db"):
        self.research_db = ResearchArticleDB(db_path)
        self.audit_manager = AuditManager(db_path)
        self.article_analyzer = ArticleAnalyzer()

    def validate_qi_project(self) -> QIProjectAssessment:
        """Perform comprehensive QI project validation"""
        print("Starting comprehensive QI project validation...")

        validation_results = []
        total_score = 0.0
        max_possible_score = sum(req.weight for req in self.QI_REQUIREMENTS.values())

        # Validate each requirement
        for req_id, requirement in self.QI_REQUIREMENTS.items():
            if requirement.required_evidence_count > 0:  # Skip non-evidence requirements
                result = self._validate_requirement(requirement)
                validation_results.append(result)
                total_score += result.compliance_score

        # Calculate overall metrics
        requirements_met = sum(1 for result in validation_results if result.met)
        compliance_percentage = (total_score / max_possible_score) * 100

        # Identify critical gaps
        critical_gaps = []
        for result in validation_results:
            if not result.met and result.compliance_score < 0.5:
                critical_gaps.extend(result.gaps)

        # Generate recommendations
        recommendations = self._generate_project_recommendations(validation_results)

        # Identify strength areas
        strength_areas = [
            result.requirement_id for result in validation_results
            if result.compliance_score >= 0.8
        ]

        # Calculate evidence and confidence distributions
        evidence_distribution = self._calculate_evidence_distribution()
        confidence_distribution = self._calculate_confidence_distribution()

        assessment = QIProjectAssessment(
            total_score=total_score,
            max_possible_score=max_possible_score,
            compliance_percentage=compliance_percentage,
            requirements_met=requirements_met,
            requirements_total=len([r for r in self.QI_REQUIREMENTS.values() if r.required_evidence_count > 0]),
            critical_gaps=critical_gaps,
            recommendations=recommendations,
            strength_areas=strength_areas,
            evidence_distribution=evidence_distribution,
            confidence_distribution=confidence_distribution,
            validation_results=validation_results,
            generated_at=datetime.now()
        )

        # Log validation completion
        self._log_validation_event("QI Project Validation Completed", {
            "total_score": total_score,
            "compliance_percentage": compliance_percentage,
            "requirements_met": requirements_met,
            "critical_gaps_count": len(critical_gaps)
        })

        return assessment

    def _validate_requirement(self, requirement: QIRequirement) -> QIValidationResult:
        """Validate a single QI requirement"""
        print(f"Validating: {requirement.category}")

        # Get relevant evidence
        evidence_items = self._get_evidence_for_requirement(requirement)

        # Filter by recency if required
        if requirement.recency_requirement_years > 0:
            cutoff_year = datetime.now().year - requirement.recency_requirement_years
            recent_evidence = [
                item for item in evidence_items
                if self._get_article_year(item['article_id']) >= cutoff_year
            ]
        else:
            recent_evidence = evidence_items

        # Filter by confidence level
        high_confidence_evidence = [
            item for item in recent_evidence
            if self._get_evidence_confidence(item['id']) >= requirement.min_confidence_level
        ]

        # Calculate compliance
        evidence_count = len(high_confidence_evidence)
        met = evidence_count >= requirement.required_evidence_count

        # Calculate average confidence
        if high_confidence_evidence:
            confidences = [self._get_evidence_confidence(item['id']) for item in high_confidence_evidence]
            average_confidence = sum(confidences) / len(confidences)
        else:
            average_confidence = 0.0

        # Calculate compliance score
        evidence_ratio = min(evidence_count / requirement.required_evidence_count, 1.0) if requirement.required_evidence_count > 0 else 1.0
        confidence_bonus = max(0, (average_confidence - requirement.min_confidence_level) * 0.5)
        compliance_score = (evidence_ratio + confidence_bonus) * requirement.weight

        # Identify gaps
        gaps = []
        if evidence_count < requirement.required_evidence_count:
            gaps.append(f"Need {requirement.required_evidence_count - evidence_count} more evidence items")
        if average_confidence < requirement.min_confidence_level:
            gaps.append(f"Evidence confidence below required level ({average_confidence:.2f} < {requirement.min_confidence_level})")
        if not self._check_validation_criteria(high_confidence_evidence, requirement.validation_criteria):
            gaps.append("Evidence doesn't meet specific QI criteria")

        # Generate recommendations
        recommendations = self._generate_requirement_recommendations(requirement, gaps, evidence_count, average_confidence)

        # Get supporting articles
        supporting_articles = list(set(item['article_id'] for item in high_confidence_evidence))

        return QIValidationResult(
            requirement_id=requirement.requirement_id,
            met=met,
            evidence_count=evidence_count,
            average_confidence=average_confidence,
            compliance_score=compliance_score,
            gaps=gaps,
            recommendations=recommendations,
            supporting_articles=supporting_articles
        )

    def _get_evidence_for_requirement(self, requirement: QIRequirement) -> List[Dict]:
        """Get evidence relevant to a specific requirement"""
        cursor = self.research_db.conn.cursor()

        # Map requirement to evidence categories
        category_mapping = {
            "problem_id": ["problem_identification", "patient_outcomes", "safety_measures"],
            "root_cause": ["root_cause_analysis"],
            "ebp_support": ["evidence_based_practice"],
            "qi_method": ["qi_methodology"],
            "implementation": ["implementation_planning", "patient_outcomes"],
            "communication": ["communication_flow"],
            "global": ["global_perspective"]
        }

        categories = category_mapping.get(requirement.requirement_id, [])

        if not categories:
            return []

        # Get evidence from relevant categories
        placeholders = ','.join('?' for _ in categories)
        cursor.execute(f"""
        SELECT e.*, a.year, a.title
        FROM evidence e
        JOIN articles a ON e.article_id = a.id
        WHERE e.relevance_category IN ({placeholders})
        ORDER BY e.id
        """, categories)

        return [dict(row) for row in cursor.fetchall()]

    def _get_article_year(self, article_id: int) -> int:
        """Get publication year for article"""
        cursor = self.research_db.conn.cursor()
        cursor.execute("SELECT year FROM articles WHERE id = ?", (article_id,))
        result = cursor.fetchone()
        return result['year'] if result and result['year'] else 0

    def _get_evidence_confidence(self, evidence_id: int) -> float:
        """Get confidence score for evidence"""
        cursor = self.research_db.conn.cursor()
        cursor.execute("SELECT confidence_score FROM evidence_confidence WHERE evidence_id = ?", (evidence_id,))
        result = cursor.fetchone()
        return result['confidence_score'] if result else 0.5  # Default confidence

    def _check_validation_criteria(self, evidence_items: List[Dict], criteria: Dict[str, List[str]]) -> bool:
        """Check if evidence meets specific validation criteria"""
        if not criteria:
            return True

        combined_content = " ".join([item.get('content', '') for item in evidence_items]).lower()

        for criterion_type, keywords in criteria.items():
            if not any(keyword.lower() in combined_content for keyword in keywords):
                return False

        return True

    def _generate_requirement_recommendations(self, requirement: QIRequirement, gaps: List[str],
                                           evidence_count: int, avg_confidence: float) -> List[str]:
        """Generate recommendations for specific requirement"""
        recommendations = []

        if evidence_count < requirement.required_evidence_count:
            needed = requirement.required_evidence_count - evidence_count
            recommendations.append(
                f"Search for {needed} more articles in {requirement.category.lower()}"
            )

        if avg_confidence < requirement.min_confidence_level:
            recommendations.append(
                "Look for higher quality evidence with better methodology and clearer outcomes"
            )

        # Specific recommendations by requirement type
        if requirement.requirement_id == "ebp_support":
            recommendations.append("Focus on peer-reviewed journal articles with DOIs")
            recommendations.append("Prioritize systematic reviews and RCTs")

        elif requirement.requirement_id == "qi_method":
            recommendations.append("Include specific PDSA cycle examples or other QI model applications")

        elif requirement.requirement_id == "problem_id":
            recommendations.append("Ensure evidence clearly links to patient outcomes and safety")

        elif requirement.requirement_id == "implementation":
            recommendations.append("Include evidence about change management and implementation strategies")

        return recommendations

    def _generate_project_recommendations(self, validation_results: List[QIValidationResult]) -> List[str]:
        """Generate overall project recommendations"""
        recommendations = []

        # Analyze overall patterns
        unmet_requirements = [r for r in validation_results if not r.met]
        low_confidence_requirements = [r for r in validation_results if r.average_confidence < 0.6]

        if len(unmet_requirements) > 3:
            recommendations.append("❌ Priority: Address multiple missing requirements before proceeding")

        if len(low_confidence_requirements) > 2:
            recommendations.append("⚠️ Focus on higher quality evidence with better confidence scores")

        # Specific recommendations
        for result in validation_results:
            if not result.met:
                recommendations.extend([f"📝 {rec}" for rec in result.recommendations[:2]])  # Top 2 recommendations

        # Evidence distribution recommendations
        evidence_dist = self._calculate_evidence_distribution()
        if sum(evidence_dist.values()) < 10:
            recommendations.append("📚 Overall: Add more articles to strengthen evidence base")

        return recommendations[:10]  # Limit to top 10 recommendations

    def _calculate_evidence_distribution(self) -> Dict[str, int]:
        """Calculate evidence distribution across categories"""
        cursor = self.research_db.conn.cursor()
        cursor.execute("""
        SELECT relevance_category, COUNT(*) as count
        FROM evidence
        WHERE relevance_category IS NOT NULL
        GROUP BY relevance_category
        """)

        return dict(cursor.fetchall())

    def _calculate_confidence_distribution(self) -> Dict[str, int]:
        """Calculate confidence score distribution"""
        cursor = self.research_db.conn.cursor()
        cursor.execute("""
        SELECT
            CASE
                WHEN confidence_score >= 0.8 THEN 'high'
                WHEN confidence_score >= 0.6 THEN 'medium'
                WHEN confidence_score >= 0.4 THEN 'low'
                ELSE 'very_low'
            END as confidence_level,
            COUNT(*) as count
        FROM evidence_confidence
        GROUP BY confidence_level
        """)

        return dict(cursor.fetchall())

    def generate_qi_compliance_report(self, assessment: QIProjectAssessment) -> str:
        """Generate detailed QI compliance report"""
        report = []
        report.append("QUALITY IMPROVEMENT PROJECT COMPLIANCE REPORT")
        report.append("=" * 60)
        report.append(f"Generated: {assessment.generated_at.strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        # Overall Score
        report.append("OVERALL ASSESSMENT")
        report.append("-" * 30)
        report.append(f"Total Score: {assessment.total_score:.1f} / {assessment.max_possible_score:.1f}")
        report.append(f"Compliance: {assessment.compliance_percentage:.1f}%")
        report.append(f"Requirements Met: {assessment.requirements_met} / {assessment.requirements_total}")
        report.append("")

        # Grade assessment
        if assessment.compliance_percentage >= 90:
            grade = "EXCELLENT ✓✓✓"
        elif assessment.compliance_percentage >= 80:
            grade = "GOOD ✓✓"
        elif assessment.compliance_percentage >= 70:
            grade = "SATISFACTORY ✓"
        else:
            grade = "NEEDS IMPROVEMENT ⚠️"

        report.append(f"Grade: {grade}")
        report.append("")

        # Requirements Breakdown
        report.append("REQUIREMENTS BREAKDOWN")
        report.append("-" * 30)
        for result in assessment.validation_results:
            req = self.QI_REQUIREMENTS[result.requirement_id]
            status = "✓ MET" if result.met else "✗ NOT MET"
            report.append(f"{req.category}: {status}")
            report.append(f"  Score: {result.compliance_score:.1f} / {req.weight}")
            report.append(f"  Evidence: {result.evidence_count} items (min: {req.required_evidence_count})")
            report.append(f"  Confidence: {result.average_confidence:.2f}")

            if result.gaps:
                report.append("  Gaps:")
                for gap in result.gaps:
                    report.append(f"    • {gap}")
            report.append("")

        # Critical Issues
        if assessment.critical_gaps:
            report.append("CRITICAL ISSUES TO ADDRESS")
            report.append("-" * 30)
            for gap in assessment.critical_gaps:
                report.append(f"❌ {gap}")
            report.append("")

        # Recommendations
        if assessment.recommendations:
            report.append("RECOMMENDATIONS")
            report.append("-" * 30)
            for rec in assessment.recommendations:
                report.append(f"{rec}")
            report.append("")

        # Evidence Statistics
        report.append("EVIDENCE STATISTICS")
        report.append("-" * 30)
        report.append("Evidence by Category:")
        for category, count in assessment.evidence_distribution.items():
            report.append(f"  {category}: {count} items")

        report.append("\nConfidence Distribution:")
        for level, count in assessment.confidence_distribution.items():
            report.append(f"  {level}: {count} items")
        report.append("")

        # Strength Areas
        if assessment.strength_areas:
            report.append("STRENGTH AREAS")
            report.append("-" * 30)
            for strength in assessment.strength_areas:
                req = self.QI_REQUIREMENTS[strength]
                report.append(f"✓ {req.category}")
            report.append("")

        return "\n".join(report)

    def cross_validate_evidence(self) -> Dict[str, Any]:
        """Perform cross-validation across all evidence"""
        cursor = self.research_db.conn.cursor()

        # Check for contradictory evidence
        contradictions = []

        # Check for duplicate content
        cursor.execute("""
        SELECT content, COUNT(*) as count, GROUP_CONCAT(id) as evidence_ids
        FROM evidence
        WHERE LENGTH(content) > 50
        GROUP BY content
        HAVING count > 1
        """)

        duplicates = cursor.fetchall()

        # Check for inconsistent findings
        # This is a simplified check - in practice, would be more sophisticated
        cursor.execute("""
        SELECT relevance_category, content
        FROM evidence
        WHERE relevance_category IN ('patient_outcomes', 'safety_measures')
        """)

        outcome_evidence = cursor.fetchall()

        return {
            "duplicate_content": [dict(row) for row in duplicates],
            "contradiction_checks": contradictions,
            "outcome_consistency": len(outcome_evidence)
        }

    def _log_validation_event(self, action: str, data: Dict):
        """Log validation events to audit system"""
        event = AuditEvent(
            event_type=AuditEventType.ANALYSIS_PERFORMED,
            timestamp=datetime.now(),
            user_action=f"QI Validation: {action}",
            data_before=None,
            data_after=json.dumps(data),
            confidence_score=None,
            validation_flags=[],
            source_reference="QI Project Validation",
            notes=f"Validation action: {action}"
        )

        self.audit_manager.audit_trail.log_event(event, "qi_validation", None)

    def close(self):
        """Close database connections"""
        self.research_db.close()
        self.audit_manager.close()


def main():
    """Command line interface for QI validator"""
    import argparse

    parser = argparse.ArgumentParser(description='QI Project Validator')
    parser.add_argument('--validate', action='store_true', help='Run full QI project validation')
    parser.add_argument('--cross-validate', action='store_true', help='Run cross-validation checks')
    parser.add_argument('--export-report', help='Export validation report to file')
    parser.add_argument('--requirement', help='Validate specific requirement only')

    args = parser.parse_args()

    validator = QIValidator()

    try:
        if args.validate or not any([args.cross_validate, args.requirement]):
            # Full validation
            assessment = validator.validate_qi_project()

            # Generate and display report
            report = validator.generate_qi_compliance_report(assessment)
            print(report)

            # Export if requested
            if args.export_report:
                with open(args.export_report, 'w', encoding='utf-8') as f:
                    f.write(report)
                print(f"\nReport exported to: {args.export_report}")

        if args.cross_validate:
            # Cross-validation
            cross_val_results = validator.cross_validate_evidence()
            print("Cross-Validation Results:")
            print(json.dumps(cross_val_results, indent=2))

        if args.requirement:
            # Single requirement validation
            if args.requirement in validator.QI_REQUIREMENTS:
                requirement = validator.QI_REQUIREMENTS[args.requirement]
                result = validator._validate_requirement(requirement)

                print(f"Validation Result for {requirement.category}:")
                print(f"Met: {result.met}")
                print(f"Evidence Count: {result.evidence_count}")
                print(f"Compliance Score: {result.compliance_score:.2f}")
                print(f"Gaps: {result.gaps}")
                print(f"Recommendations: {result.recommendations}")
            else:
                print(f"Unknown requirement: {args.requirement}")
                print(f"Available: {list(validator.QI_REQUIREMENTS.keys())}")

    finally:
        validator.close()


if __name__ == "__main__":
    main()