"""Proposal Generation Agent - Generates novel research proposals"""

import json
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass, asdict

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from utils.llm_client import LLMClient
from .literature_survey import LiteratureSurvey
from .gap_analysis import GapAnalysis, ResearchGap


@dataclass
class ResearchProposal:
    """A complete research proposal"""
    title: str
    abstract: str
    research_question: str
    hypothesis: str
    methodology: Dict[str, Any]
    expected_contributions: List[str]
    datasets: List[str]
    baselines: List[str]
    evaluation_metrics: List[str]
    timeline: Dict[str, str]
    risks: List[str]


class ProposalAgent:
    """Agent for generating novel research proposals"""

    def __init__(self, config: Dict[str, Any], llm_client: LLMClient):
        self.config = config
        self.llm = llm_client
        self.num_proposals = config.get("proposal", {}).get("num_ideas", 3)

    def generate_proposals(
        self,
        survey: LiteratureSurvey,
        gap_analysis: GapAnalysis,
        output_dir: Path
    ) -> List[ResearchProposal]:
        """Generate research proposals based on gaps"""

        print(f"\n{'='*60}")
        print(f"PROPOSAL GENERATION")
        print(f"{'='*60}\n")

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        # Select top gaps to address
        top_gaps = [g for g in gap_analysis.gaps if g.id in gap_analysis.prioritized_gaps[:self.num_proposals]]

        print(f"📝 Generating {len(top_gaps)} research proposals...\n")

        proposals = []
        for i, gap in enumerate(top_gaps, 1):
            print(f"  [{i}/{len(top_gaps)}] Creating proposal for: {gap.title}")
            proposal = self._generate_single_proposal(gap, survey)
            proposals.append(proposal)

        # Save all proposals
        self._save_proposals(proposals, output_dir)

        print(f"\n✓ Generated {len(proposals)} research proposals\n")

        return proposals

    def _generate_single_proposal(
        self,
        gap: ResearchGap,
        survey: LiteratureSurvey
    ) -> ResearchProposal:
        """Generate a complete research proposal for a gap"""

        prompt = f"""Generate a complete research proposal to address this research gap:

**Research Gap**: {gap.title}
{gap.description}

**Context**:
- Field: {survey.topic}
- SOTA Methods: {json.dumps([m['name'] for m in survey.sota_methods], indent=2)}
- Common Datasets: {json.dumps(survey.common_datasets, indent=2)}
- Potential Impact: {gap.potential_impact}

Create a detailed research proposal with:

1. **Title**: Catchy, descriptive title
2. **Abstract**: 200-word summary
3. **Research Question**: Specific, answerable question
4. **Hypothesis**: Testable hypothesis
5. **Methodology**:
   - Proposed approach
   - Model architecture (if applicable)
   - Training procedure
   - Implementation details
6. **Expected Contributions**: Novel contributions this will make
7. **Datasets**: What data will be used
8. **Baselines**: What to compare against
9. **Evaluation Metrics**: How to measure success
10. **Timeline**: Rough timeline for implementation
11. **Risks**: Potential challenges and mitigation

Be specific and technically sound. This should be implementable."""

        schema = {
            "title": "string",
            "abstract": "string",
            "research_question": "string",
            "hypothesis": "string",
            "methodology": {
                "approach": "string",
                "architecture": "string",
                "training": "string",
                "implementation_details": "string"
            },
            "expected_contributions": ["string"],
            "datasets": ["string"],
            "baselines": ["string"],
            "evaluation_metrics": ["string"],
            "timeline": {
                "phase1": "string",
                "phase2": "string",
                "phase3": "string"
            },
            "risks": ["string"]
        }

        result = self.llm.generate_structured(prompt, schema=schema)

        return ResearchProposal(
            title=result.get("title", gap.title),
            abstract=result.get("abstract", ""),
            research_question=result.get("research_question", ""),
            hypothesis=result.get("hypothesis", ""),
            methodology=result.get("methodology", {}),
            expected_contributions=result.get("expected_contributions", []),
            datasets=result.get("datasets", []),
            baselines=result.get("baselines", []),
            evaluation_metrics=result.get("evaluation_metrics", []),
            timeline=result.get("timeline", {}),
            risks=result.get("risks", [])
        )

    def select_best_proposal(
        self,
        proposals: List[ResearchProposal],
        criteria: Dict[str, float] = None
    ) -> ResearchProposal:
        """Select the best proposal based on criteria"""

        if len(proposals) == 1:
            return proposals[0]

        if criteria is None:
            criteria = {
                "novelty": 0.3,
                "feasibility": 0.3,
                "impact": 0.2,
                "clarity": 0.2
            }

        proposals_data = [
            {
                "title": p.title,
                "abstract": p.abstract,
                "methodology": p.methodology,
                "contributions": p.expected_contributions
            }
            for p in proposals
        ]

        prompt = f"""Select the best research proposal based on these criteria:

Criteria (weights):
{json.dumps(criteria, indent=2)}

Proposals:
{json.dumps(proposals_data, indent=2)}

Consider:
- Novelty: How original is the approach?
- Feasibility: Can this actually be implemented?
- Impact: Will this make a significant contribution?
- Clarity: Is the proposal well-defined?

Return the index (0-based) of the best proposal and reasoning."""

        schema = {
            "best_index": "number",
            "reasoning": "string"
        }

        result = self.llm.generate_structured(prompt, schema=schema)
        best_idx = result.get("best_index", 0)

        print(f"\n✓ Selected proposal: {proposals[best_idx].title}")
        print(f"  Reasoning: {result.get('reasoning', '')}\n")

        return proposals[best_idx]

    def _save_proposals(self, proposals: List[ResearchProposal], output_dir: Path):
        """Save proposals to disk"""

        # Save all proposals as JSON
        proposals_file = output_dir / "proposals.json"
        proposals_file.write_text(json.dumps([asdict(p) for p in proposals], indent=2))

        # Save each proposal as markdown
        for i, proposal in enumerate(proposals, 1):
            report = self._generate_proposal_report(proposal)
            report_file = output_dir / f"proposal_{i}.md"
            report_file.write_text(report)

    def _generate_proposal_report(self, proposal: ResearchProposal) -> str:
        """Generate markdown report for proposal"""

        report = f"""# {proposal.title}

## Abstract

{proposal.abstract}

## Research Question

{proposal.research_question}

## Hypothesis

{proposal.hypothesis}

## Methodology

### Approach
{proposal.methodology.get('approach', '')}

### Architecture
{proposal.methodology.get('architecture', '')}

### Training Procedure
{proposal.methodology.get('training', '')}

### Implementation Details
{proposal.methodology.get('implementation_details', '')}

## Expected Contributions

"""
        for i, contrib in enumerate(proposal.expected_contributions, 1):
            report += f"{i}. {contrib}\n"

        report += "\n## Datasets\n\n"
        for dataset in proposal.datasets:
            report += f"- {dataset}\n"

        report += "\n## Baselines\n\n"
        for baseline in proposal.baselines:
            report += f"- {baseline}\n"

        report += "\n## Evaluation Metrics\n\n"
        for metric in proposal.evaluation_metrics:
            report += f"- {metric}\n"

        report += "\n## Timeline\n\n"
        for phase, desc in proposal.timeline.items():
            report += f"**{phase}**: {desc}\n"

        report += "\n## Risks and Mitigation\n\n"
        for i, risk in enumerate(proposal.risks, 1):
            report += f"{i}. {risk}\n"

        return report
