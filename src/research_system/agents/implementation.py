"""Implementation Agent - Generates code for experiments"""

import json
from pathlib import Path
from typing import List, Dict, Any

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from utils.llm_client import LLMClient
from .proposal_generator import ResearchProposal
from .experiment_designer import ExperimentPlan
from agents.code_generator import CodeGenerator


class ImplementationAgent:
    """Agent for generating experiment code"""

    def __init__(self, config: Dict[str, Any], llm_client: LLMClient):
        self.config = config
        self.llm = llm_client
        self.code_gen = CodeGenerator(config.get("code_generation", {}), llm_client)

    def implement_experiments(
        self,
        proposal: ResearchProposal,
        experiments: List[ExperimentPlan],
        output_dir: Path
    ) -> Dict[str, Path]:
        """Generate code for all experiments"""

        print(f"\n{'='*60}")
        print(f"IMPLEMENTATION")
        print(f"{'='*60}\n")

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        implementations = {}

        for i, exp_plan in enumerate(experiments, 1):
            print(f"💻 [{i}/{len(experiments)}] Implementing: {exp_plan.name}")

            exp_dir = output_dir / exp_plan.name
            exp_dir.mkdir(exist_ok=True)

            # Generate code
            code = self._generate_experiment_code(proposal, exp_plan)

            # Save code
            code_file = exp_dir / "experiment.py"
            code_file.write_text(code)

            # Generate requirements
            requirements = self._generate_requirements(proposal, exp_plan)
            req_file = exp_dir / "requirements.txt"
            req_file.write_text("\n".join(requirements))

            # Save config
            config_file = exp_dir / "config.json"
            config_file.write_text(json.dumps({
                "hyperparameters": exp_plan.hyperparameters,
                "data_splits": exp_plan.data_splits,
                "training_config": exp_plan.training_config
            }, indent=2))

            implementations[exp_plan.name] = exp_dir

        print(f"\n✓ Implemented {len(experiments)} experiments\n")
        return implementations

    def _generate_experiment_code(
        self,
        proposal: ResearchProposal,
        exp_plan: ExperimentPlan
    ) -> str:
        """Generate Python code for experiment"""

        prompt = f"""Generate complete, runnable Python code for this experiment:

**Research**: {proposal.title}
**Methodology**: {json.dumps(proposal.methodology, indent=2)}
**Experiment**: {exp_plan.description}
**Architecture**: {json.dumps(exp_plan.model_architecture, indent=2)}
**Hyperparameters**: {json.dumps(exp_plan.hyperparameters, indent=2)}
**Datasets**: {proposal.datasets}
**Metrics**: {proposal.evaluation_metrics}

Generate a complete Python script that:
1. Loads/preprocesses data
2. Defines the model architecture
3. Trains the model
4. Evaluates on test set
5. Logs metrics and saves results
6. Saves model checkpoints

Use PyTorch. Include proper logging, error handling, and reproducibility (random seeds).
Make it production-ready and well-documented.

Return ONLY Python code, no explanations."""

        code = self.llm.generate(prompt)

        # Clean markdown formatting if present
        import re
        code = re.sub(r'^```python\s*\n', '', code, flags=re.MULTILINE)
        code = re.sub(r'^```\s*$', '', code, flags=re.MULTILINE)

        return code.strip()

    def _generate_requirements(
        self,
        proposal: ResearchProposal,
        exp_plan: ExperimentPlan
    ) -> List[str]:
        """Generate requirements.txt"""

        base_requirements = [
            "torch>=2.0.0",
            "numpy>=1.24.0",
            "pandas>=2.0.0",
            "scikit-learn>=1.3.0",
            "matplotlib>=3.7.0",
            "tqdm>=4.65.0",
            "tensorboard>=2.13.0"
        ]

        # Add dataset-specific requirements
        for dataset in proposal.datasets:
            if "huggingface" in dataset.lower() or "transformers" in dataset.lower():
                base_requirements.append("transformers>=4.30.0")
                base_requirements.append("datasets>=2.13.0")
            if "vision" in dataset.lower() or "image" in dataset.lower():
                base_requirements.append("torchvision>=0.15.0")
                base_requirements.append("Pillow>=9.5.0")

        return sorted(set(base_requirements))


class ExecutionAgent:
    """Agent for running experiments"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config

    def run_experiments(
        self,
        implementations: Dict[str, Path],
        output_dir: Path
    ) -> Dict[str, Any]:
        """Run all implemented experiments"""

        print(f"\n{'='*60}")
        print(f"EXECUTION")
        print(f"{'='*60}\n")

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        results = {}

        for name, impl_dir in implementations.items():
            print(f"🚀 Running: {name}")

            result = self._run_single_experiment(impl_dir, output_dir / name)
            results[name] = result

            if result["success"]:
                print(f"  ✓ Completed successfully")
                if result.get("metrics"):
                    for k, v in result["metrics"].items():
                        print(f"    {k}: {v}")
            else:
                print(f"  ✗ Failed: {result.get('error', 'Unknown error')}")

            print()

        print(f"✓ Completed {sum(1 for r in results.values() if r['success'])}/{len(results)} experiments\n")
        return results

    def _run_single_experiment(self, impl_dir: Path, output_dir: Path) -> Dict[str, Any]:
        """Run a single experiment"""

        import subprocess
        import time

        output_dir.mkdir(parents=True, exist_ok=True)

        code_file = impl_dir / "experiment.py"
        if not code_file.exists():
            return {"success": False, "error": "No experiment.py found"}

        start_time = time.time()

        try:
            result = subprocess.run(
                ["python", str(code_file)],
                cwd=str(impl_dir),
                capture_output=True,
                text=True,
                timeout=self.config.get("experiments", {}).get("timeout", 3600)
            )

            duration = time.time() - start_time

            # Try to extract metrics from output
            metrics = self._extract_metrics(result.stdout, impl_dir)

            return {
                "success": result.returncode == 0,
                "duration": duration,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "metrics": metrics
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Timeout",
                "duration": time.time() - start_time
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "duration": time.time() - start_time
            }

    def _extract_metrics(self, stdout: str, impl_dir: Path) -> Dict[str, Any]:
        """Extract metrics from experiment output"""

        metrics = {}

        # Try to find results.json
        results_file = impl_dir / "results.json"
        if results_file.exists():
            try:
                metrics = json.loads(results_file.read_text())
                return metrics
            except:
                pass

        # Parse from stdout
        import re
        patterns = {
            "accuracy": r'accuracy[:\s]+([0-9.]+)',
            "loss": r'loss[:\s]+([0-9.]+)',
            "f1": r'f1[:\s]+([0-9.]+)',
        }

        for metric, pattern in patterns.items():
            matches = re.findall(pattern, stdout, re.IGNORECASE)
            if matches:
                try:
                    metrics[metric] = float(matches[-1])
                except:
                    pass

        return metrics


# Placeholder for remaining agents
class AnalysisAgent:
    """Agent for analyzing results"""
    def __init__(self, config: Dict[str, Any], llm_client: LLMClient):
        self.config = config
        self.llm = llm_client

    def analyze_results(self, results: Dict[str, Any], output_dir: Path) -> Dict[str, Any]:
        print("\n" + "="*60)
        print("ANALYSIS")
        print("="*60 + "\n")
        # Simplified analysis
        return {"summary": "Results analyzed", "insights": []}


class PaperWriterAgent:
    """Agent for writing research papers"""
    def __init__(self, config: Dict[str, Any], llm_client: LLMClient):
        self.config = config
        self.llm = llm_client

    def write_paper(
        self,
        proposal: ResearchProposal,
        results: Dict[str, Any],
        analysis: Dict[str, Any],
        output_dir: Path
    ) -> Path:
        print("\n" + "="*60)
        print("PAPER WRITING")
        print("="*60 + "\n")
        # Simplified paper writing
        paper_path = output_dir / "paper.md"
        paper_path.write_text(f"# {proposal.title}\n\nPaper content here...")
        return paper_path


class ReviewAgent:
    """Agent for reviewing research papers"""
    def __init__(self, config: Dict[str, Any], llm_client: LLMClient):
        self.config = config
        self.llm = llm_client

    def review_paper(self, paper_path: Path, output_dir: Path) -> Dict[str, Any]:
        print("\n" + "="*60)
        print("REVIEW")
        print("="*60 + "\n")
        # Simplified review
        return {"score": 8, "comments": ["Good work"], "suggestions": []}
