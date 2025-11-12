"""Main orchestrator for end-to-end research system"""

import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

import sys
sys.path.append(str(Path(__file__).parent.parent))

from utils.llm_client import LLMClient
from research_system.agents import (
    LiteratureSurveyAgent,
    GapAnalysisAgent,
    ProposalAgent,
    ExperimentDesignAgent,
    ImplementationAgent,
    ExecutionAgent,
    AnalysisAgent,
    PaperWriterAgent,
    ReviewAgent
)


class ResearchOrchestrator:
    """Orchestrates the complete research pipeline"""

    def __init__(self, config_path: str = "config.yaml"):
        """Initialize research orchestrator"""

        # Load config
        with open(config_path) as f:
            self.config = yaml.safe_load(f)

        # Initialize LLM
        self.llm = LLMClient(self.config["llm"])

        # Initialize agents
        self.literature_agent = LiteratureSurveyAgent(self.config, self.llm)
        self.gap_agent = GapAnalysisAgent(self.config, self.llm)
        self.proposal_agent = ProposalAgent(self.config, self.llm)
        self.experiment_designer = ExperimentDesignAgent(self.config, self.llm)
        self.implementation_agent = ImplementationAgent(self.config, self.llm)
        self.execution_agent = ExecutionAgent(self.config)
        self.analysis_agent = AnalysisAgent(self.config, self.llm)
        self.paper_writer = PaperWriterAgent(self.config, self.llm)
        self.review_agent = ReviewAgent(self.config, self.llm)

        print("✓ Research system initialized\n")

    def conduct_research(
        self,
        topic: str,
        output_dir: Optional[str] = None,
        max_papers: Optional[int] = None,
        skip_experiments: bool = False
    ) -> Dict[str, Any]:
        """Conduct complete research project from topic to paper"""

        print("\n" + "="*70)
        print(f" AUTONOMOUS RESEARCH SYSTEM")
        print(f" Topic: {topic}")
        print("="*70 + "\n")

        # Create output directory
        if output_dir is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_topic = topic[:30].replace(" ", "_").lower()
            output_dir = f"research_projects/{safe_topic}_{timestamp}"

        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        results = {"topic": topic, "output_dir": str(output_path)}

        try:
            # Stage 1: Literature Survey
            print("\n📚 STAGE 1: Literature Survey\n")
            survey = self.literature_agent.conduct_survey(
                topic=topic,
                output_dir=output_path / "01_literature"
            )
            results["literature_survey"] = survey

            # Stage 2: Gap Analysis
            print("\n🎯 STAGE 2: Gap Analysis\n")
            gap_analysis = self.gap_agent.analyze_gaps(
                survey=survey,
                output_dir=output_path / "02_gaps"
            )
            results["gap_analysis"] = gap_analysis

            # Stage 3: Proposal Generation
            print("\n💡 STAGE 3: Proposal Generation\n")
            proposals = self.proposal_agent.generate_proposals(
                survey=survey,
                gap_analysis=gap_analysis,
                output_dir=output_path / "03_proposals"
            )

            # Select best proposal
            selected_proposal = self.proposal_agent.select_best_proposal(proposals)
            results["proposal"] = selected_proposal

            # Save selected proposal
            import json
            from dataclasses import asdict
            proposal_file = output_path / "03_proposals" / "selected_proposal.json"
            proposal_file.write_text(json.dumps(asdict(selected_proposal), indent=2))

            # Stage 4: Experiment Design
            print("\n🧪 STAGE 4: Experiment Design\n")
            experiment_plans = self.experiment_designer.design_experiments(
                proposal=selected_proposal,
                output_dir=output_path / "04_experiments_design"
            )
            results["experiment_plans"] = experiment_plans

            if not skip_experiments:
                # Stage 5: Implementation
                print("\n💻 STAGE 5: Implementation\n")
                implementations = self.implementation_agent.implement_experiments(
                    proposal=selected_proposal,
                    experiments=experiment_plans,
                    output_dir=output_path / "05_implementation"
                )
                results["implementations"] = implementations

                # Stage 6: Execution
                print("\n🚀 STAGE 6: Execution\n")
                experiment_results = self.execution_agent.run_experiments(
                    implementations=implementations,
                    output_dir=output_path / "06_results"
                )
                results["experiment_results"] = experiment_results

                # Stage 7: Analysis
                print("\n📊 STAGE 7: Analysis\n")
                analysis = self.analysis_agent.analyze_results(
                    results=experiment_results,
                    output_dir=output_path / "07_analysis"
                )
                results["analysis"] = analysis

                # Stage 8: Paper Writing
                print("\n📝 STAGE 8: Paper Writing\n")
                paper_path = self.paper_writer.write_paper(
                    proposal=selected_proposal,
                    results=experiment_results,
                    analysis=analysis,
                    output_dir=output_path / "08_paper"
                )
                results["paper_path"] = str(paper_path)

                # Stage 9: Review
                print("\n✅ STAGE 9: Review\n")
                review = self.review_agent.review_paper(
                    paper_path=paper_path,
                    output_dir=output_path / "09_review"
                )
                results["review"] = review

            # Generate final summary
            self._generate_final_summary(results, output_path)

            print("\n" + "="*70)
            print(" ✓ RESEARCH PROJECT COMPLETE!")
            print("="*70 + "\n")
            print(f"📁 Output directory: {output_path}")
            print(f"📄 Proposal: {selected_proposal.title}")

            if not skip_experiments:
                successful = sum(1 for r in results.get("experiment_results", {}).values() if r.get("success"))
                total = len(results.get("experiment_results", {}))
                print(f"🧪 Experiments: {successful}/{total} successful")
                if results.get("paper_path"):
                    print(f"📝 Paper: {results['paper_path']}")

            print()

            return results

        except Exception as e:
            print(f"\n❌ ERROR: {e}\n")
            import traceback
            traceback.print_exc()
            results["error"] = str(e)
            return results

    def _generate_final_summary(self, results: Dict[str, Any], output_dir: Path):
        """Generate final summary report"""

        summary = f"""# Research Project Summary

## Topic
{results['topic']}

## Proposal
**Title**: {results['proposal'].title}

**Abstract**: {results['proposal'].abstract}

**Research Question**: {results['proposal'].research_question}

## Literature Survey
- Papers analyzed: {len(results['literature_survey'].papers)}
- Trends identified: {len(results['literature_survey'].trends)}
- Research gaps: {len(results['literature_survey'].research_gaps)}

## Experiments
"""

        if "experiment_results" in results:
            for name, result in results["experiment_results"].items():
                status = "✓" if result.get("success") else "✗"
                summary += f"- {status} {name}\n"

                if result.get("metrics"):
                    for metric, value in result["metrics"].items():
                        summary += f"  - {metric}: {value}\n"

        summary += f"\n## Output Directory\n{output_dir}\n"

        summary_file = output_dir / "README.md"
        summary_file.write_text(summary)
