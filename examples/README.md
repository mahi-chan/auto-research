# Examples

This directory contains example scripts demonstrating various use cases for Auto-Research.

## Available Examples

### 1. `basic_usage.py`

Demonstrates fundamental usage patterns:
- Processing papers from ArXiv
- Analyzing without running experiments
- Full research loop with experiments
- Processing local PDFs

**Run it:**
```bash
cd examples
python basic_usage.py
```

### 2. `advanced_usage.py`

Shows advanced features:
- Generating experiment variations
- Getting feedback on research decisions
- Batch processing multiple papers
- Custom refinement loops

**Run it:**
```bash
cd examples
python advanced_usage.py
```

## Before Running Examples

1. Make sure you've installed dependencies:
   ```bash
   pip install -r ../requirements.txt
   ```

2. Configure your API key in `../config.yaml` or set environment variable:
   ```bash
   export OPENAI_API_KEY="your-key-here"
   ```

3. Adjust paper URLs in examples to real ArXiv papers you want to analyze

## Example Workflow

A typical research workflow with Auto-Research:

```python
from src.main import ResearchAssistant

# 1. Initialize
assistant = ResearchAssistant()

# 2. Process paper (full loop)
results = assistant.process_paper(
    paper_source="https://arxiv.org/abs/2301.00001",
    run_experiments=True,
    max_iterations=5
)

# 3. Review results
print(results['analysis'].summary)
print(results['suggestions'])

# 4. Access generated code
experiment = results['experiment']
print(f"Code location: {experiment.output_path}")

# 5. Review and modify generated code if needed
# Edit experiments/<name>/experiment.py

# 6. Re-run with modifications
modified_result = assistant.experiment_runner.run_experiment(
    experiment,
    override_config={"training": {"epochs": 200}}
)

# 7. Get suggestions for next steps
next_steps = assistant.suggestion_engine.suggest_next_steps(
    results['summary'],
    results['analysis'],
    completed_experiments=[experiment.name]
)
```

## Tips

- Start with `basic_usage.py` to understand core functionality
- Use `--no-experiments` flag initially to save time/costs
- Review generated code before running experiments
- Customize configs in `config.yaml` for your needs
- Check logs in `../logs/` if something goes wrong

## Custom Examples

Feel free to create your own examples! Common use cases:

### Meta-analysis
Process multiple related papers and compare approaches:
```python
papers = ["arxiv_id1", "arxiv_id2", "arxiv_id3"]
results = [assistant.process_paper(p, run_experiments=False) for p in papers]
# Compare key_contributions, methods, results
```

### Reproducibility Study
Try to reproduce paper results:
```python
results = assistant.process_paper(paper_url, run_experiments=True)
comparison = results['analysis'].comparison_to_paper
print(f"Our results vs paper: {comparison['differences']}")
```

### Method Exploration
Generate variations of a method:
```python
base_experiment = results['experiment']
variations = [
    {"model": {"architecture": "resnet50"}},
    {"model": {"architecture": "efficientnet"}},
    {"model": {"architecture": "vit"}},
]
varied_exps = code_gen.generate_variations(base_experiment, variations)
```

## Need Help?

- Check `../QUICKSTART.md` for setup help
- Read `../README.md` for architecture details
- See `../CONTRIBUTING.md` to add your own examples
