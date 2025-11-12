"""Gap Analysis Agent - Identifies research opportunities"""

import json
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass, asdict

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from utils.llm_client import LLMClient
from .literature_survey import LiteratureSurvey


@dataclass
class ResearchGap:
    """A single research gap"""
    id: str
    title: str
    description: str
    importance: str  # high, medium, low
    feasibility: str  # high, medium, low
    related_work: List[str]
    potential_impact: str
    required_resources: List[str]


@dataclass
class GapAnalysis:
    """Results of gap analysis"""
    gaps: List[ResearchGap]
    prioritized_gaps: List[str]  # Gap IDs in priority order
    summary: str


class GapAnalysisAgent:
    """Agent for identifying and analyzing research gaps"""

    def __init__(self, config: Dict[str, Any], llm_client: LLMClient):
        self.config = config
        self.llm = llm_client

    def analyze_gaps(
        self,
        survey: LiteratureSurvey,
        output_dir: Path
    ) -> GapAnalysis:
        """Analyze literature survey to identify research gaps"""

        print(f"\n{'='*60}")
        print(f"GAP ANALYSIS")
        print(f"{'='*60}\n")

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        # Step 1: Extract initial gaps from survey
        print("🔍 Identifying research gaps...")
        raw_gaps = survey.research_gaps

        # Step 2: Expand and detail each gap
        print(f"📝 Analyzing {len(raw_gaps)} gaps in detail...\n")
        detailed_gaps = []

        for i, gap_desc in enumerate(raw_gaps, 1):
            print(f"  [{i}/{len(raw_gaps)}] Analyzing: {gap_desc[:60]}...")
            gap = self._analyze_single_gap(gap_desc, survey)
            detailed_gaps.append(gap)

        # Step 3: Identify additional gaps through comparison
        print("\n🔬 Identifying additional gaps through cross-analysis...")
        additional_gaps = self._find_hidden_gaps(survey, detailed_gaps)
        detailed_gaps.extend(additional_gaps)

        print(f"✓ Total gaps identified: {len(detailed_gaps)}\n")

        # Step 4: Prioritize gaps
        print("📊 Prioritizing research opportunities...")
        prioritized = self._prioritize_gaps(detailed_gaps, survey)

        # Step 5: Generate summary
        summary = self._generate_summary(detailed_gaps, prioritized, survey)

        analysis = GapAnalysis(
            gaps=detailed_gaps,
            prioritized_gaps=prioritized,
            summary=summary
        )

        # Save results
        self._save_analysis(analysis, output_dir)

        print("✓ Gap analysis complete!\n")
        print(f"  High-priority gaps: {sum(1 for g in detailed_gaps if g.importance == 'high')}")
        print(f"  Feasible gaps: {sum(1 for g in detailed_gaps if g.feasibility == 'high')}\n")

        return analysis

    def _analyze_single_gap(
        self,
        gap_description: str,
        survey: LiteratureSurvey
    ) -> ResearchGap:
        """Analyze a single research gap in detail"""

        prompt = f"""Analyze this research gap in detail:

Gap: {gap_description}

Context from literature survey:
- Topic: {survey.topic}
- Trends: {survey.trends}
- SOTA Methods: {[m['name'] for m in survey.sota_methods]}

Provide:
1. Clear title for this research gap
2. Detailed description (what's missing and why it matters)
3. Importance (high/medium/low) and justification
4. Feasibility (high/medium/low) considering resources and complexity
5. Related work that attempted similar things
6. Potential impact if addressed
7. Required resources (data, compute, expertise)"""

        schema = {
            "title": "string",
            "description": "string",
            "importance": "high|medium|low",
            "importance_reason": "string",
            "feasibility": "high|medium|low",
            "feasibility_reason": "string",
            "related_work": ["string"],
            "potential_impact": "string",
            "required_resources": ["string"]
        }

        result = self.llm.generate_structured(prompt, schema=schema)

        # Generate unique ID
        gap_id = gap_description[:30].replace(" ", "_").lower()

        return ResearchGap(
            id=gap_id,
            title=result.get("title", gap_description),
            description=result.get("description", ""),
            importance=result.get("importance", "medium"),
            feasibility=result.get("feasibility", "medium"),
            related_work=result.get("related_work", []),
            potential_impact=result.get("potential_impact", ""),
            required_resources=result.get("required_resources", [])
        )

    def _find_hidden_gaps(
        self,
        survey: LiteratureSurvey,
        existing_gaps: List[ResearchGap]
    ) -> List[ResearchGap]:
        """Find additional gaps through cross-analysis of papers"""

        prompt = f"""Analyze these research papers to find gaps not yet identified:

Papers analyzed: {len(survey.papers)}

Current trends:
{json.dumps(survey.trends, indent=2)}

SOTA methods:
{json.dumps([m['name'] for m in survey.sota_methods], indent=2)}

Already identified gaps:
{json.dumps([g.title for g in existing_gaps], indent=2)}

Find 2-3 additional research gaps by:
1. Comparing different approaches (what combinations haven't been tried?)
2. Looking at limitations mentioned across papers
3. Identifying underexplored directions
4. Finding missing baselines or comparisons

Return gaps not already listed above."""

        schema = {
            "additional_gaps": [
                {
                    "title": "string",
                    "description": "string",
                    "importance": "high|medium|low",
                    "feasibility": "high|medium|low",
                    "related_work": ["string"],
                    "potential_impact": "string",
                    "required_resources": ["string"]
                }
            ]
        }

        result = self.llm.generate_structured(prompt, schema=schema)
        gaps_data = result.get("additional_gaps", [])

        gaps = []
        for gap_data in gaps_data:
            gap_id = gap_data["title"][:30].replace(" ", "_").lower()
            gaps.append(ResearchGap(
                id=gap_id,
                title=gap_data.get("title", ""),
                description=gap_data.get("description", ""),
                importance=gap_data.get("importance", "medium"),
                feasibility=gap_data.get("feasibility", "medium"),
                related_work=gap_data.get("related_work", []),
                potential_impact=gap_data.get("potential_impact", ""),
                required_resources=gap_data.get("required_resources", [])
            ))

        return gaps

    def _prioritize_gaps(
        self,
        gaps: List[ResearchGap],
        survey: LiteratureSurvey
    ) -> List[str]:
        """Prioritize gaps based on multiple criteria"""

        gaps_for_ranking = [
            {
                "id": g.id,
                "title": g.title,
                "importance": g.importance,
                "feasibility": g.feasibility,
                "potential_impact": g.potential_impact
            }
            for g in gaps
        ]

        prompt = f"""Prioritize these research gaps for a new research project:

Topic: {survey.topic}

Gaps:
{json.dumps(gaps_for_ranking, indent=2)}

Rank them considering:
1. Importance (scientific value)
2. Feasibility (can be done in reasonable time)
3. Novelty (how unexplored)
4. Impact (potential for significant contribution)

Return gap IDs in priority order (highest priority first)."""

        schema = {"prioritized_ids": ["string"]}

        result = self.llm.generate_structured(prompt, schema=schema)
        return result.get("prioritized_ids", [g.id for g in gaps])

    def _generate_summary(
        self,
        gaps: List[ResearchGap],
        prioritized: List[str],
        survey: LiteratureSurvey
    ) -> str:
        """Generate summary of gap analysis"""

        high_priority_gaps = [g for g in gaps if g.id in prioritized[:3]]

        summary = f"""Gap Analysis for: {survey.topic}

Identified {len(gaps)} research gaps from analyzing {len(survey.papers)} papers.

Top 3 Priority Research Opportunities:

"""
        for i, gap_id in enumerate(prioritized[:3], 1):
            gap = next(g for g in gaps if g.id == gap_id)
            summary += f"{i}. {gap.title}\n"
            summary += f"   {gap.description[:200]}...\n"
            summary += f"   Importance: {gap.importance} | Feasibility: {gap.feasibility}\n\n"

        return summary

    def _save_analysis(self, analysis: GapAnalysis, output_dir: Path):
        """Save gap analysis results"""

        # Save JSON
        analysis_file = output_dir / "gap_analysis.json"
        analysis_file.write_text(json.dumps(asdict(analysis), indent=2))

        # Save readable report
        report = self._generate_report(analysis)
        report_file = output_dir / "gap_analysis_report.md"
        report_file.write_text(report)

    def _generate_report(self, analysis: GapAnalysis) -> str:
        """Generate human-readable report"""

        report = f"""# Research Gap Analysis

{analysis.summary}

## All Identified Gaps

"""
        for i, gap_id in enumerate(analysis.prioritized_gaps, 1):
            gap = next(g for g in analysis.gaps if g.id == gap_id)

            report += f"### {i}. {gap.title}\n\n"
            report += f"**Importance**: {gap.importance} | **Feasibility**: {gap.feasibility}\n\n"
            report += f"{gap.description}\n\n"
            report += f"**Potential Impact**: {gap.potential_impact}\n\n"

            if gap.required_resources:
                report += f"**Required Resources**: {', '.join(gap.required_resources)}\n\n"

            if gap.related_work:
                report += f"**Related Work**: {', '.join(gap.related_work)}\n\n"

            report += "---\n\n"

        return report
