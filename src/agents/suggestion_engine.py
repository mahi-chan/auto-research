"""Decision support and suggestion engine"""

import json
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from .summarizer import PaperSummary
from .result_analyzer import Analysis
from ..utils.llm_client import LLMClient


@dataclass
class Suggestion:
    """A single suggestion"""
    category: str
    priority: str  # high, medium, low
    title: str
    description: str
    rationale: str
    action_items: List[str]
    references: List[str]


class SuggestionEngine:
    """Provide decision support and suggestions"""

    def __init__(self, config: Dict[str, Any], llm_client: LLMClient):
        self.config = config
        self.llm = llm_client
        self.areas = config.get("areas", [
            "data_quality",
            "model_architecture",
            "training_process",
            "evaluation_metrics",
            "reproducibility"
        ])
        self.provide_references = config.get("provide_references", True)

    def generate_suggestions(
        self,
        paper_summary: PaperSummary,
        analysis: Optional[Analysis] = None,
        user_decisions: Optional[Dict[str, Any]] = None
    ) -> List[Suggestion]:
        """Generate suggestions across all areas"""

        suggestions = []

        # Generate suggestions for each area
        for area in self.areas:
            area_suggestions = self._generate_area_suggestions(
                area,
                paper_summary,
                analysis,
                user_decisions
            )
            suggestions.extend(area_suggestions)

        # Sort by priority
        priority_order = {"high": 0, "medium": 1, "low": 2}
        suggestions.sort(key=lambda s: priority_order.get(s.priority, 3))

        return suggestions

    def _generate_area_suggestions(
        self,
        area: str,
        paper_summary: PaperSummary,
        analysis: Optional[Analysis],
        user_decisions: Optional[Dict[str, Any]]
    ) -> List[Suggestion]:
        """Generate suggestions for a specific area"""

        area_prompts = {
            "data_quality": self._prompt_data_quality,
            "model_architecture": self._prompt_model_architecture,
            "training_process": self._prompt_training_process,
            "evaluation_metrics": self._prompt_evaluation_metrics,
            "reproducibility": self._prompt_reproducibility
        }

        if area not in area_prompts:
            return []

        prompt = area_prompts[area](paper_summary, analysis, user_decisions)

        schema = {
            "suggestions": [
                {
                    "priority": "high|medium|low",
                    "title": "string",
                    "description": "string",
                    "rationale": "string",
                    "action_items": ["string"],
                    "references": ["string"]
                }
            ]
        }

        try:
            result = self.llm.generate_structured(prompt, schema=schema)
            suggestions_data = result.get("suggestions", [])

            suggestions = []
            for s in suggestions_data:
                suggestions.append(Suggestion(
                    category=area,
                    priority=s.get("priority", "medium"),
                    title=s.get("title", ""),
                    description=s.get("description", ""),
                    rationale=s.get("rationale", ""),
                    action_items=s.get("action_items", []),
                    references=s.get("references", [])
                ))

            return suggestions

        except Exception as e:
            print(f"Error generating suggestions for {area}: {e}")
            return []

    def _prompt_data_quality(
        self,
        paper_summary: PaperSummary,
        analysis: Optional[Analysis],
        user_decisions: Optional[Dict[str, Any]]
    ) -> str:
        return f"""Provide suggestions for improving data quality and preprocessing:

**Paper**: {paper_summary.title}
**Datasets**: {json.dumps(paper_summary.datasets, indent=2)}
**Methods**: {json.dumps(paper_summary.methods, indent=2)}

{self._add_analysis_context(analysis)}

Focus on:
- Data collection and curation
- Preprocessing steps
- Data augmentation strategies
- Handling missing/noisy data
- Dataset balance and bias

Provide 2-3 prioritized suggestions."""

    def _prompt_model_architecture(
        self,
        paper_summary: PaperSummary,
        analysis: Optional[Analysis],
        user_decisions: Optional[Dict[str, Any]]
    ) -> str:
        return f"""Provide suggestions for model architecture and design:

**Paper**: {paper_summary.title}
**Methods**: {json.dumps(paper_summary.methods, indent=2)}

{self._add_analysis_context(analysis)}

Focus on:
- Architecture choices and alternatives
- Model capacity and complexity
- Regularization techniques
- Layer configurations
- Attention mechanisms or other components

Provide 2-3 prioritized suggestions."""

    def _prompt_training_process(
        self,
        paper_summary: PaperSummary,
        analysis: Optional[Analysis],
        user_decisions: Optional[Dict[str, Any]]
    ) -> str:
        return f"""Provide suggestions for improving the training process:

**Paper**: {paper_summary.title}
**Experiments**: {json.dumps(paper_summary.experiments, indent=2)}

{self._add_analysis_context(analysis)}

Focus on:
- Optimization algorithms
- Learning rate schedules
- Batch size and gradient accumulation
- Training stability
- Convergence criteria
- Early stopping strategies

Provide 2-3 prioritized suggestions."""

    def _prompt_evaluation_metrics(
        self,
        paper_summary: PaperSummary,
        analysis: Optional[Analysis],
        user_decisions: Optional[Dict[str, Any]]
    ) -> str:
        return f"""Provide suggestions for evaluation metrics and procedures:

**Paper**: {paper_summary.title}
**Experiments**: {json.dumps(paper_summary.experiments, indent=2)}

{self._add_analysis_context(analysis)}

Focus on:
- Appropriate metrics for the task
- Additional metrics to consider
- Evaluation protocols
- Cross-validation strategies
- Statistical significance testing
- Fairness and bias metrics

Provide 2-3 prioritized suggestions."""

    def _prompt_reproducibility(
        self,
        paper_summary: PaperSummary,
        analysis: Optional[Analysis],
        user_decisions: Optional[Dict[str, Any]]
    ) -> str:
        return f"""Provide suggestions for improving reproducibility:

**Paper**: {paper_summary.title}
**Code Availability**: {paper_summary.code_availability or 'Not mentioned'}

{self._add_analysis_context(analysis)}

Focus on:
- Random seed management
- Environment specification
- Hyperparameter documentation
- Code organization and documentation
- Data versioning
- Experiment tracking

Provide 2-3 prioritized suggestions."""

    def _add_analysis_context(self, analysis: Optional[Analysis]) -> str:
        """Add analysis context to prompt if available"""
        if not analysis:
            return ""

        return f"""
**Current Performance**: {json.dumps(analysis.performance, indent=2)}
**Identified Issues**: {json.dumps(analysis.issues, indent=2)}
**Existing Recommendations**: {json.dumps(analysis.recommendations, indent=2)}

Consider these when making suggestions."""

    def review_user_decision(
        self,
        decision: Dict[str, Any],
        paper_summary: PaperSummary,
        context: Optional[str] = None
    ) -> Dict[str, Any]:
        """Review and provide feedback on a user's decision"""

        prompt = f"""Review this research decision and provide constructive feedback:

**Paper Context**: {paper_summary.title}

**User Decision**:
{json.dumps(decision, indent=2)}

{f"**Additional Context**: {context}" if context else ""}

Provide:
1. Assessment of the decision (good, needs improvement, problematic)
2. Strengths of the approach
3. Potential issues or risks
4. Alternative approaches to consider
5. Specific recommendations

Be constructive and helpful."""

        schema = {
            "assessment": "good|needs_improvement|problematic",
            "strengths": ["string"],
            "issues": ["string"],
            "alternatives": ["string"],
            "recommendations": ["string"]
        }

        review = self.llm.generate_structured(prompt, schema=schema)
        return review

    def suggest_next_steps(
        self,
        paper_summary: PaperSummary,
        analysis: Analysis,
        completed_experiments: List[str]
    ) -> List[Dict[str, Any]]:
        """Suggest next steps in the research process"""

        prompt = f"""Based on the current progress, suggest next steps:

**Paper**: {paper_summary.title}

**Analysis Summary**:
{analysis.summary}

**Completed Experiments**:
{json.dumps(completed_experiments, indent=2)}

**Recommendations**:
{json.dumps(analysis.recommendations, indent=2)}

Suggest 3-5 concrete next steps to advance the research.
Prioritize based on:
- Potential impact
- Feasibility
- Addressing current gaps

For each step, provide:
- Description
- Expected outcome
- Estimated effort
- Prerequisites"""

        schema = {
            "next_steps": [
                {
                    "description": "string",
                    "expected_outcome": "string",
                    "estimated_effort": "low|medium|high",
                    "prerequisites": ["string"]
                }
            ]
        }

        result = self.llm.generate_structured(prompt, schema=schema)
        return result.get("next_steps", [])

    def format_suggestions_report(self, suggestions: List[Suggestion]) -> str:
        """Format suggestions as a human-readable report"""

        report_lines = ["# Research Suggestions Report\n"]

        # Group by category
        by_category = {}
        for suggestion in suggestions:
            if suggestion.category not in by_category:
                by_category[suggestion.category] = []
            by_category[suggestion.category].append(suggestion)

        for category, cat_suggestions in by_category.items():
            report_lines.append(f"\n## {category.replace('_', ' ').title()}\n")

            for i, sug in enumerate(cat_suggestions, 1):
                priority_emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}
                emoji = priority_emoji.get(sug.priority, "⚪")

                report_lines.append(f"### {i}. {sug.title} {emoji}")
                report_lines.append(f"\n**Priority**: {sug.priority}")
                report_lines.append(f"\n{sug.description}")
                report_lines.append(f"\n**Rationale**: {sug.rationale}")

                if sug.action_items:
                    report_lines.append("\n**Action Items**:")
                    for item in sug.action_items:
                        report_lines.append(f"- {item}")

                if sug.references and self.provide_references:
                    report_lines.append("\n**References**:")
                    for ref in sug.references:
                        report_lines.append(f"- {ref}")

                report_lines.append("\n")

        return "\n".join(report_lines)
