"""Experiment Design Agent - Designs detailed experiments"""

import json
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass, asdict

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from utils.llm_client import LLMClient
from .proposal_generator import ResearchProposal


@dataclass
class ExperimentPlan:
    """Detailed experiment plan"""
    name: str
    description: str
    model_architecture: Dict[str, Any]
    hyperparameters: Dict[str, Any]
    data_splits: Dict[str, float]
    training_config: Dict[str, Any]
    evaluation_protocol: Dict[str, Any]
    ablation_studies: List[Dict[str, Any]]
    expected_runtime: str


class ExperimentDesignAgent:
    """Agent for designing detailed experiment plans"""

    def __init__(self, config: Dict[str, Any], llm_client: LLMClient):
        self.config = config
        self.llm = llm_client

    def design_experiments(
        self,
        proposal: ResearchProposal,
        output_dir: Path
    ) -> List[ExperimentPlan]:
        """Design detailed experiment plans from proposal"""

        print(f"\n{'='*60}")
        print(f"EXPERIMENT DESIGN")
        print(f"{'='*60}\n")

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        # Generate main experiment
        print("🔬 Designing main experiment...")
        main_experiment = self._design_main_experiment(proposal)

        # Generate ablation studies
        print("📊 Designing ablation studies...")
        ablations = self._design_ablations(proposal, main_experiment)

        experiments = [main_experiment] + ablations

        # Save experiment plans
        self._save_experiments(experiments, output_dir)

        print(f"\n✓ Designed {len(experiments)} experiments\n")
        return experiments

    def _design_main_experiment(self, proposal: ResearchProposal) -> ExperimentPlan:
        """Design the main experiment"""

        prompt = f"""Design a detailed experiment plan for this research proposal:

**Title**: {proposal.title}
**Methodology**: {json.dumps(proposal.methodology, indent=2)}
**Datasets**: {proposal.datasets}
**Metrics**: {proposal.evaluation_metrics}

Provide:
1. Model architecture (layers, dimensions, components)
2. Hyperparameters (learning rate, batch size, epochs, etc.)
3. Data splits (train/val/test percentages)
4. Training configuration (optimizer, scheduler, etc.)
5. Evaluation protocol (when to evaluate, how to report)
6. Expected runtime estimate

Be specific enough that this can be directly implemented."""

        schema = {
            "name": "string",
            "description": "string",
            "model_architecture": {
                "layers": ["string"],
                "dimensions": {},
                "components": ["string"]
            },
            "hyperparameters": {
                "learning_rate": "number",
                "batch_size": "number",
                "epochs": "number",
                "optimizer": "string"
            },
            "data_splits": {
                "train": "number",
                "val": "number",
                "test": "number"
            },
            "training_config": {
                "optimizer": "string",
                "scheduler": "string",
                "gradient_clipping": "string",
                "early_stopping": "string"
            },
            "evaluation_protocol": {
                "eval_frequency": "string",
                "metrics": ["string"],
                "reporting": "string"
            },
            "expected_runtime": "string"
        }

        result = self.llm.generate_structured(prompt, schema=schema)

        return ExperimentPlan(
            name="main_experiment",
            description=result.get("description", "Main experiment"),
            model_architecture=result.get("model_architecture", {}),
            hyperparameters=result.get("hyperparameters", {}),
            data_splits=result.get("data_splits", {"train": 0.8, "val": 0.1, "test": 0.1}),
            training_config=result.get("training_config", {}),
            evaluation_protocol=result.get("evaluation_protocol", {}),
            ablation_studies=[],
            expected_runtime=result.get("expected_runtime", "Unknown")
        )

    def _design_ablations(
        self,
        proposal: ResearchProposal,
        main_experiment: ExperimentPlan
    ) -> List[ExperimentPlan]:
        """Design ablation studies"""

        prompt = f"""Design 2-3 ablation studies for this experiment:

**Main Experiment**: {main_experiment.description}
**Architecture**: {json.dumps(main_experiment.model_architecture, indent=2)}

Ablation studies should test:
- Key components (what happens without X?)
- Design choices (alternatives to Y?)
- Hyperparameter sensitivity

Each ablation should change ONE aspect to isolate its effect."""

        schema = {
            "ablations": [
                {
                    "name": "string",
                    "description": "string",
                    "changes": {"what_changed": "string", "why": "string"},
                    "expected_outcome": "string"
                }
            ]
        }

        result = self.llm.generate_structured(prompt, schema=schema)
        ablations_data = result.get("ablations", [])

        ablations = []
        for abl in ablations_data:
            # Copy main experiment and modify
            plan = ExperimentPlan(
                name=abl["name"].replace(" ", "_").lower(),
                description=abl["description"],
                model_architecture=main_experiment.model_architecture.copy(),
                hyperparameters=main_experiment.hyperparameters.copy(),
                data_splits=main_experiment.data_splits.copy(),
                training_config=main_experiment.training_config.copy(),
                evaluation_protocol=main_experiment.evaluation_protocol.copy(),
                ablation_studies=[abl["changes"]],
                expected_runtime=main_experiment.expected_runtime
            )
            ablations.append(plan)

        return ablations

    def _save_experiments(self, experiments: List[ExperimentPlan], output_dir: Path):
        """Save experiment plans"""

        # Save as JSON
        plans_file = output_dir / "experiment_plans.json"
        plans_file.write_text(json.dumps([asdict(e) for e in experiments], indent=2))

        # Save readable report
        report = self._generate_report(experiments)
        report_file = output_dir / "experiment_design.md"
        report_file.write_text(report)

    def _generate_report(self, experiments: List[ExperimentPlan]) -> str:
        """Generate readable experiment design report"""

        report = "# Experiment Design\n\n"

        for exp in experiments:
            report += f"## {exp.name.replace('_', ' ').title()}\n\n"
            report += f"{exp.description}\n\n"

            report += "### Model Architecture\n"
            report += f"```json\n{json.dumps(exp.model_architecture, indent=2)}\n```\n\n"

            report += "### Hyperparameters\n"
            for k, v in exp.hyperparameters.items():
                report += f"- **{k}**: {v}\n"

            report += "\n### Data Splits\n"
            for k, v in exp.data_splits.items():
                report += f"- **{k}**: {v*100:.0f}%\n"

            report += f"\n**Expected Runtime**: {exp.expected_runtime}\n\n"
            report += "---\n\n"

        return report
