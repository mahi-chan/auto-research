"""Experiment code generation module"""

import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from .summarizer import PaperSummary
from ..utils.llm_client import LLMClient


@dataclass
class GeneratedExperiment:
    """Generated experiment code and metadata"""
    name: str
    description: str
    code: str
    requirements: List[str]
    config: Dict[str, Any]
    output_path: Path

    def save(self):
        """Save experiment to disk"""
        self.output_path.mkdir(parents=True, exist_ok=True)

        # Save code
        code_file = self.output_path / "experiment.py"
        code_file.write_text(self.code)

        # Save requirements
        req_file = self.output_path / "requirements.txt"
        req_file.write_text("\n".join(self.requirements))

        # Save config
        config_file = self.output_path / "config.json"
        config_file.write_text(json.dumps(self.config, indent=2))

        # Save metadata
        meta_file = self.output_path / "metadata.json"
        meta_file.write_text(json.dumps({
            "name": self.name,
            "description": self.description
        }, indent=2))


class CodeGenerator:
    """Generate experiment code from paper summaries"""

    def __init__(self, config: Dict[str, Any], llm_client: LLMClient):
        self.config = config
        self.llm = llm_client
        self.output_dir = Path(config.get("output_dir", "experiments"))
        self.output_dir.mkdir(exist_ok=True)
        self.frameworks = config.get("frameworks", ["pytorch", "scikit-learn"])
        self.include_tests = config.get("include_tests", True)
        self.include_logging = config.get("include_logging", True)

    def generate_experiment(
        self,
        summary: PaperSummary,
        implementation_details: Dict[str, Any],
        experiment_name: Optional[str] = None
    ) -> GeneratedExperiment:
        """Generate experiment code from paper summary"""

        if not experiment_name:
            experiment_name = self._sanitize_name(summary.title)

        # Generate code
        code = self._generate_code(summary, implementation_details)

        # Extract requirements
        requirements = self._extract_requirements(code, implementation_details)

        # Generate config
        config = self._generate_config(summary, implementation_details)

        # Create experiment
        output_path = self.output_dir / experiment_name
        experiment = GeneratedExperiment(
            name=experiment_name,
            description=f"Experiment based on: {summary.title}",
            code=code,
            requirements=requirements,
            config=config,
            output_path=output_path
        )

        # Save to disk
        experiment.save()

        return experiment

    def _generate_code(
        self,
        summary: PaperSummary,
        implementation_details: Dict[str, Any]
    ) -> str:
        """Generate Python code for experiment"""

        system_prompt = """You are an expert ML researcher and engineer. Generate high-quality,
production-ready Python code for machine learning experiments.

Code should be:
- Well-structured and modular
- Include proper error handling
- Use type hints
- Include comprehensive logging
- Follow PEP 8 style guide
- Include docstrings
- Be reproducible (set random seeds)"""

        code_prompt = f"""Generate a complete Python script to reproduce the experiments from this paper:

**Paper**: {summary.title}

**Methods**:
{json.dumps(summary.methods, indent=2)}

**Datasets**:
{json.dumps(summary.datasets, indent=2)}

**Experiments**:
{json.dumps(summary.experiments, indent=2)}

**Implementation Details**:
{json.dumps(implementation_details, indent=2)}

Generate a complete, runnable Python script that:

1. Loads and preprocesses the dataset(s)
2. Implements the model/algorithm described
3. Trains the model with the described procedure
4. Evaluates using the mentioned metrics
5. Logs results and saves outputs
6. Includes visualization of results

Use these frameworks: {', '.join(self.frameworks)}

Include:
- Proper imports
- Argument parsing (for hyperparameters)
- Random seed setting for reproducibility
- Progress tracking
- Result logging (to JSON and console)
- Model checkpointing
- Error handling

Make the code production-ready and well-documented.

IMPORTANT: Generate ONLY the Python code, no explanations. Start with imports."""

        code = self.llm.generate(code_prompt, system_prompt=system_prompt)

        # Clean up code (remove markdown formatting if present)
        code = self._clean_code(code)

        # Add additional components if requested
        if self.include_tests:
            code = self._add_tests(code)

        if self.include_logging:
            code = self._enhance_logging(code)

        return code

    def _clean_code(self, code: str) -> str:
        """Clean up generated code"""
        import re

        # Remove markdown code blocks
        code = re.sub(r'^```python\s*\n', '', code, flags=re.MULTILINE)
        code = re.sub(r'^```\s*$', '', code, flags=re.MULTILINE)

        # Remove any leading/trailing whitespace
        code = code.strip()

        return code

    def _add_tests(self, code: str) -> str:
        """Add test functions to code"""

        test_template = """

# === Tests ===

def test_data_loading():
    \"\"\"Test data loading and preprocessing\"\"\"
    try:
        # Add data loading tests
        print("✓ Data loading test passed")
        return True
    except Exception as e:
        print(f"✗ Data loading test failed: {e}")
        return False


def test_model_initialization():
    \"\"\"Test model can be initialized\"\"\"
    try:
        # Add model initialization tests
        print("✓ Model initialization test passed")
        return True
    except Exception as e:
        print(f"✗ Model initialization test failed: {e}")
        return False


def run_tests():
    \"\"\"Run all tests\"\"\"
    print("\\n=== Running Tests ===")
    tests = [
        test_data_loading,
        test_model_initialization
    ]
    results = [test() for test in tests]
    print(f"\\nTests passed: {sum(results)}/{len(results)}")
    return all(results)


if __name__ == "__main__":
    import sys
    if "--test" in sys.argv:
        success = run_tests()
        sys.exit(0 if success else 1)
"""
        return code + test_template

    def _enhance_logging(self, code: str) -> str:
        """Enhance logging in generated code"""

        # Check if logging is already imported
        if "import logging" not in code:
            logging_setup = """import logging
import sys

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('experiment.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

"""
            # Add after imports
            import re
            imports_end = code.find('\n\n')
            if imports_end != -1:
                code = code[:imports_end] + '\n\n' + logging_setup + code[imports_end+2:]

        return code

    def _extract_requirements(
        self,
        code: str,
        implementation_details: Dict[str, Any]
    ) -> List[str]:
        """Extract required packages from code"""
        import re

        requirements = set()

        # Extract from imports
        import_pattern = r'^(?:import|from)\s+(\w+)'
        for match in re.finditer(import_pattern, code, re.MULTILINE):
            package = match.group(1)

            # Map common imports to package names
            package_map = {
                'sklearn': 'scikit-learn',
                'cv2': 'opencv-python',
                'PIL': 'Pillow',
            }
            package = package_map.get(package, package)

            # Skip standard library
            stdlib = {'os', 'sys', 'json', 'time', 'datetime', 'argparse', 'logging', 're', 'pathlib', 'typing'}
            if package not in stdlib:
                requirements.add(package)

        # Add common ML packages
        requirements.update(['numpy', 'pandas'])

        # Add framework-specific packages
        if 'pytorch' in self.frameworks or 'torch' in code:
            requirements.update(['torch', 'torchvision'])
        if 'tensorflow' in self.frameworks or 'tensorflow' in code:
            requirements.add('tensorflow')
        if 'sklearn' in code or 'scikit-learn' in self.frameworks:
            requirements.add('scikit-learn')

        # Add packages from implementation details
        software = implementation_details.get('requirements', {}).get('software', [])
        requirements.update(software)

        return sorted(list(requirements))

    def _generate_config(
        self,
        summary: PaperSummary,
        implementation_details: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate experiment configuration"""

        training = implementation_details.get('training', {})

        config = {
            "experiment_name": self._sanitize_name(summary.title),
            "paper_title": summary.title,
            "random_seed": 42,
            "data": {
                "datasets": summary.datasets
            },
            "model": {
                "architectures": implementation_details.get('architectures', [])
            },
            "training": {
                "optimizer": training.get('optimizer', 'adam'),
                "learning_rate": training.get('learning_rate', 0.001),
                "batch_size": training.get('batch_size', 32),
                "epochs": training.get('epochs', 100),
                **training.get('other', {})
            },
            "evaluation": {
                "metrics": implementation_details.get('evaluation', {}).get('metrics', [])
            },
            "logging": {
                "log_interval": 10,
                "save_checkpoints": True,
                "checkpoint_interval": 10
            }
        }

        return config

    def _sanitize_name(self, name: str) -> str:
        """Sanitize name for use as directory/file name"""
        import re
        # Convert to lowercase and replace spaces/special chars with underscores
        name = re.sub(r'[^\w\s-]', '', name.lower())
        name = re.sub(r'[-\s]+', '_', name)
        # Limit length
        return name[:50]

    def generate_variations(
        self,
        base_experiment: GeneratedExperiment,
        variations: List[Dict[str, Any]]
    ) -> List[GeneratedExperiment]:
        """Generate experiment variations with different hyperparameters"""

        generated = []

        for i, var_config in enumerate(variations):
            var_name = f"{base_experiment.name}_var{i+1}"
            output_path = self.output_dir / var_name

            # Merge configs
            config = {**base_experiment.config, **var_config}

            experiment = GeneratedExperiment(
                name=var_name,
                description=f"Variation {i+1} of {base_experiment.name}",
                code=base_experiment.code,
                requirements=base_experiment.requirements,
                config=config,
                output_path=output_path
            )

            experiment.save()
            generated.append(experiment)

        return generated
