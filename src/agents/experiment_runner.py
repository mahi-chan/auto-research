"""Experiment execution and management module"""

import json
import time
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
from dataclasses import dataclass, asdict
from .code_generator import GeneratedExperiment
from ..utils.sandbox import CodeSandbox


@dataclass
class ExperimentResult:
    """Result of experiment execution"""
    experiment_name: str
    success: bool
    start_time: str
    end_time: str
    duration: float
    exit_code: int
    stdout: str
    stderr: str
    metrics: Dict[str, Any]
    artifacts: List[str]
    error: Optional[str] = None

    def save(self, output_path: Path):
        """Save results to disk"""
        output_path.mkdir(parents=True, exist_ok=True)
        result_file = output_path / "results.json"
        result_file.write_text(json.dumps(asdict(self), indent=2))


class ExperimentRunner:
    """Execute and manage experiments"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.sandbox = CodeSandbox(
            timeout=config.get("timeout", 3600),
            max_memory=config.get("resources", {}).get("max_memory", "8GB"),
            max_cpu=config.get("resources", {}).get("max_cpu", 4),
            use_docker=config.get("sandbox", False)
        )
        self.auto_install = config.get("auto_install_deps", True)
        self.tracking_backend = config.get("tracking", {}).get("backend", "local")

    def run_experiment(
        self,
        experiment: GeneratedExperiment,
        override_config: Optional[Dict[str, Any]] = None
    ) -> ExperimentResult:
        """Run a single experiment"""

        print(f"\n{'='*60}")
        print(f"Running experiment: {experiment.name}")
        print(f"{'='*60}\n")

        start_time = datetime.now()
        work_dir = experiment.output_path

        try:
            # Install dependencies if needed
            if self.auto_install:
                print("Installing dependencies...")
                install_result = self.sandbox.install_requirements(
                    experiment.requirements,
                    work_dir
                )
                if not install_result["success"]:
                    raise RuntimeError(f"Failed to install dependencies: {install_result['stderr']}")
                print("✓ Dependencies installed\n")

            # Prepare configuration
            config = experiment.config.copy()
            if override_config:
                config.update(override_config)

            # Save config to work directory
            config_file = work_dir / "config.json"
            config_file.write_text(json.dumps(config, indent=2))

            # Set up environment variables
            env_vars = {
                "CONFIG_PATH": str(config_file),
                "EXPERIMENT_NAME": experiment.name,
                "OUTPUT_DIR": str(work_dir / "outputs")
            }

            # Create outputs directory
            (work_dir / "outputs").mkdir(exist_ok=True)

            # Run experiment
            print("Executing experiment...")
            print(f"Timeout: {self.sandbox.timeout}s\n")

            exec_result = self.sandbox.execute_python(
                experiment.code,
                work_dir=work_dir,
                env_vars=env_vars
            )

            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()

            print(f"\n{'='*60}")
            print(f"Execution completed in {duration:.2f}s")
            print(f"{'='*60}\n")

            # Extract metrics from output
            metrics = self._extract_metrics(exec_result["stdout"], work_dir)

            # Find artifacts
            artifacts = self._find_artifacts(work_dir)

            # Create result
            result = ExperimentResult(
                experiment_name=experiment.name,
                success=exec_result["success"],
                start_time=start_time.isoformat(),
                end_time=end_time.isoformat(),
                duration=duration,
                exit_code=exec_result["returncode"],
                stdout=exec_result["stdout"],
                stderr=exec_result["stderr"],
                metrics=metrics,
                artifacts=artifacts,
                error=exec_result.get("error")
            )

            # Save results
            result.save(work_dir)

            # Print summary
            self._print_result_summary(result)

            return result

        except Exception as e:
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()

            result = ExperimentResult(
                experiment_name=experiment.name,
                success=False,
                start_time=start_time.isoformat(),
                end_time=end_time.isoformat(),
                duration=duration,
                exit_code=-1,
                stdout="",
                stderr=str(e),
                metrics={},
                artifacts=[],
                error=str(e)
            )

            result.save(work_dir)
            print(f"\n✗ Experiment failed: {e}\n")

            return result

    def run_multiple(
        self,
        experiments: List[GeneratedExperiment],
        max_concurrent: Optional[int] = None
    ) -> List[ExperimentResult]:
        """Run multiple experiments"""

        if max_concurrent is None:
            max_concurrent = self.config.get("max_concurrent", 1)

        results = []

        if max_concurrent == 1:
            # Sequential execution
            for exp in experiments:
                result = self.run_experiment(exp)
                results.append(result)
        else:
            # Parallel execution (simplified - would need proper concurrency)
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor(max_workers=max_concurrent) as executor:
                futures = [executor.submit(self.run_experiment, exp) for exp in experiments]
                results = [f.result() for f in concurrent.futures.as_completed(futures)]

        return results

    def _extract_metrics(self, stdout: str, work_dir: Path) -> Dict[str, Any]:
        """Extract metrics from experiment output"""
        metrics = {}

        # Try to find JSON metrics file
        metrics_file = work_dir / "outputs" / "metrics.json"
        if metrics_file.exists():
            try:
                metrics = json.loads(metrics_file.read_text())
                return metrics
            except:
                pass

        # Try to parse from stdout
        import re

        # Common metric patterns
        patterns = {
            "accuracy": r'accuracy[:\s]+([0-9.]+)',
            "loss": r'loss[:\s]+([0-9.]+)',
            "f1_score": r'f1[:\s]+([0-9.]+)',
            "precision": r'precision[:\s]+([0-9.]+)',
            "recall": r'recall[:\s]+([0-9.]+)',
            "epoch": r'epoch[:\s]+(\d+)',
        }

        for metric_name, pattern in patterns.items():
            matches = re.findall(pattern, stdout, re.IGNORECASE)
            if matches:
                # Take the last value
                try:
                    value = float(matches[-1])
                    metrics[metric_name] = value
                except:
                    pass

        return metrics

    def _find_artifacts(self, work_dir: Path) -> List[str]:
        """Find generated artifacts"""
        artifacts = []

        outputs_dir = work_dir / "outputs"
        if outputs_dir.exists():
            for item in outputs_dir.rglob("*"):
                if item.is_file():
                    artifacts.append(str(item.relative_to(work_dir)))

        return artifacts

    def _print_result_summary(self, result: ExperimentResult):
        """Print experiment result summary"""

        status = "✓ SUCCESS" if result.success else "✗ FAILED"
        print(f"\n{status}")
        print(f"Duration: {result.duration:.2f}s")

        if result.metrics:
            print("\nMetrics:")
            for key, value in result.metrics.items():
                print(f"  {key}: {value}")

        if result.artifacts:
            print(f"\nArtifacts: {len(result.artifacts)} files generated")

        if result.error:
            print(f"\nError: {result.error}")

        print()
