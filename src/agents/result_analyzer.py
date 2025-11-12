"""Result analysis and refinement module"""

import re
import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from .experiment_runner import ExperimentResult
from .summarizer import PaperSummary
from ..utils.llm_client import LLMClient


@dataclass
class Analysis:
    """Analysis of experiment results"""
    summary: str
    performance: Dict[str, Any]
    comparison_to_paper: Dict[str, Any]
    issues: List[str]
    recommendations: List[str]


class ResultAnalyzer:
    """Analyze experiment results and suggest refinements"""

    def __init__(self, config: Dict[str, Any], llm_client: LLMClient):
        self.config = config
        self.llm = llm_client
        self.improvement_threshold = config.get("improvement_threshold", 0.05)

    def analyze_results(
        self,
        results: List[ExperimentResult],
        paper_summary: PaperSummary
    ) -> Analysis:
        """Analyze experiment results"""

        # Aggregate results
        aggregated = self._aggregate_results(results)

        # Compare to paper's reported results
        comparison = self._compare_to_paper(aggregated, paper_summary)

        # Identify issues
        issues = self._identify_issues(results, aggregated)

        # Generate recommendations
        recommendations = self._generate_recommendations(
            aggregated,
            comparison,
            issues,
            paper_summary
        )

        # Generate summary
        summary = self._generate_summary(aggregated, comparison)

        return Analysis(
            summary=summary,
            performance=aggregated,
            comparison_to_paper=comparison,
            issues=issues,
            recommendations=recommendations
        )

    def _aggregate_results(self, results: List[ExperimentResult]) -> Dict[str, Any]:
        """Aggregate metrics across experiments"""

        aggregated = {
            "total_experiments": len(results),
            "successful": sum(1 for r in results if r.success),
            "failed": sum(1 for r in results if not r.success),
            "avg_duration": sum(r.duration for r in results) / len(results) if results else 0,
            "metrics": {}
        }

        # Aggregate metrics
        all_metrics = {}
        for result in results:
            if result.success:
                for metric, value in result.metrics.items():
                    if metric not in all_metrics:
                        all_metrics[metric] = []
                    all_metrics[metric].append(value)

        # Calculate statistics
        for metric, values in all_metrics.items():
            if values:
                aggregated["metrics"][metric] = {
                    "mean": sum(values) / len(values),
                    "min": min(values),
                    "max": max(values),
                    "count": len(values)
                }

        return aggregated

    def _compare_to_paper(
        self,
        aggregated: Dict[str, Any],
        paper_summary: PaperSummary
    ) -> Dict[str, Any]:
        """Compare results to paper's reported results"""

        # Extract reported metrics from paper
        # This is a simplified version - would need more sophisticated parsing
        reported = {}

        # Use LLM to extract reported metrics
        prompt = f"""Extract the quantitative results reported in this paper:

Title: {paper_summary.title}
Results: {paper_summary.results}

List the main performance metrics and their values (e.g., accuracy: 0.95).
Return as JSON: {{"metric_name": value}}"""

        try:
            reported = self.llm.generate_structured(
                prompt,
                schema={"metrics": {}}
            ).get("metrics", {})
        except:
            reported = {}

        # Compare
        comparison = {
            "reported_metrics": reported,
            "our_metrics": aggregated.get("metrics", {}),
            "differences": {}
        }

        for metric, our_stats in aggregated.get("metrics", {}).items():
            if metric in reported:
                our_value = our_stats["mean"]
                reported_value = reported[metric]
                difference = our_value - reported_value
                relative_diff = (difference / reported_value) * 100 if reported_value != 0 else 0

                comparison["differences"][metric] = {
                    "absolute": difference,
                    "relative_percent": relative_diff,
                    "better": difference > 0  # Assuming higher is better
                }

        return comparison

    def _identify_issues(
        self,
        results: List[ExperimentResult],
        aggregated: Dict[str, Any]
    ) -> List[str]:
        """Identify issues in experiment execution"""

        issues = []

        # Check failure rate
        if aggregated["failed"] > 0:
            failure_rate = aggregated["failed"] / aggregated["total_experiments"]
            if failure_rate > 0.2:
                issues.append(f"High failure rate: {failure_rate*100:.1f}% of experiments failed")

        # Check for errors in stderr
        for result in results:
            if result.stderr and not result.success:
                # Extract common errors
                if "out of memory" in result.stderr.lower():
                    issues.append("Out of memory errors detected")
                elif "cuda" in result.stderr.lower() and "not available" in result.stderr.lower():
                    issues.append("CUDA/GPU issues detected")
                elif "module not found" in result.stderr.lower():
                    issues.append("Missing dependencies detected")

        # Check for suspiciously poor performance
        for metric, stats in aggregated.get("metrics", {}).items():
            if "accuracy" in metric.lower() and stats["mean"] < 0.5:
                issues.append(f"Low {metric}: {stats['mean']:.3f} (possible implementation issue)")

        return list(set(issues))  # Remove duplicates

    def _generate_recommendations(
        self,
        aggregated: Dict[str, Any],
        comparison: Dict[str, Any],
        issues: List[str],
        paper_summary: PaperSummary
    ) -> List[str]:
        """Generate recommendations for improvement"""

        prompt = f"""Analyze these experiment results and provide recommendations for improvement:

**Paper**: {paper_summary.title}

**Our Results**:
{json.dumps(aggregated, indent=2)}

**Comparison to Paper**:
{json.dumps(comparison, indent=2)}

**Identified Issues**:
{json.dumps(issues, indent=2)}

**Paper's Methods**:
{json.dumps(paper_summary.methods, indent=2)}

Provide 5-10 specific, actionable recommendations to improve the results.
Focus on:
1. Addressing identified issues
2. Closing the gap with paper's reported results (if any)
3. Improving training procedures
4. Data preprocessing and augmentation
5. Hyperparameter tuning
6. Architecture modifications

Be specific and technical."""

        response = self.llm.generate(prompt)

        # Parse recommendations
        recommendations = []
        for line in response.split('\n'):
            line = line.strip()
            if re.match(r'^[\d\-\*]+\.?\s+', line):
                rec = re.sub(r'^[\d\-\*]+\.?\s+', '', line)
                if rec:
                    recommendations.append(rec)

        return recommendations

    def _generate_summary(
        self,
        aggregated: Dict[str, Any],
        comparison: Dict[str, Any]
    ) -> str:
        """Generate human-readable summary"""

        summary_parts = []

        summary_parts.append(f"Ran {aggregated['total_experiments']} experiments")
        summary_parts.append(f"Success rate: {aggregated['successful']}/{aggregated['total_experiments']}")

        if aggregated.get("metrics"):
            summary_parts.append("\nPerformance:")
            for metric, stats in aggregated["metrics"].items():
                summary_parts.append(f"  {metric}: {stats['mean']:.4f} (±{stats['max']-stats['min']:.4f})")

        if comparison.get("differences"):
            summary_parts.append("\nComparison to paper:")
            for metric, diff in comparison["differences"].items():
                status = "↑" if diff["better"] else "↓"
                summary_parts.append(
                    f"  {metric}: {status} {diff['relative_percent']:+.1f}% "
                    f"({diff['absolute']:+.4f})"
                )

        return "\n".join(summary_parts)

    def suggest_refinements(
        self,
        analysis: Analysis,
        current_config: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Suggest configuration refinements"""

        prompt = f"""Based on this analysis, suggest configuration refinements:

**Current Configuration**:
{json.dumps(current_config, indent=2)}

**Analysis**:
{analysis.summary}

**Recommendations**:
{json.dumps(analysis.recommendations, indent=2)}

Suggest 3-5 specific configuration changes to try.
For each suggestion, provide the exact configuration parameters to modify.

Return as JSON array:
[
  {{
    "name": "descriptive name",
    "rationale": "why this should help",
    "changes": {{"param": "value"}}
  }}
]"""

        refinements = self.llm.generate_structured(
            prompt,
            schema={"refinements": []}
        ).get("refinements", [])

        return refinements
