# Quick Start Guide

Get started with Auto-Research in 5 minutes!

## Prerequisites

- Python 3.10 or higher
- pip package manager
- (Optional) Docker for sandboxed execution
- OpenAI API key or local LLM setup

## Installation

### 1. Clone or download the repository

```bash
git clone <repository-url>
cd auto-research
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure

```bash
# Copy example config
cp config.yaml.example config.yaml

# Edit config.yaml and add your API key
# Set your OPENAI_API_KEY environment variable:
export OPENAI_API_KEY="your-api-key-here"
```

Or edit `config.yaml` directly:

```yaml
llm:
  provider: "openai"
  model: "gpt-4-turbo-preview"
  api_key: "your-api-key-here"  # Or use environment variable
```

## Basic Usage

### Option 1: Interactive Mode (Recommended for beginners)

```bash
python src/main.py --interactive
```

Then follow the prompts to:
- Process papers from ArXiv
- Analyze local PDFs
- Search for papers

### Option 2: Command Line

**Analyze a paper from ArXiv:**

```bash
python src/main.py --paper-url "https://arxiv.org/abs/2301.00001"
```

**Analyze without running experiments:**

```bash
python src/main.py --paper-url "https://arxiv.org/abs/2301.00001" --no-experiments
```

**Process a local PDF:**

```bash
python src/main.py --paper-path "papers/my_paper.pdf"
```

### Option 3: Python API

```python
from src.main import ResearchAssistant

# Initialize
assistant = ResearchAssistant(config_path="config.yaml")

# Process a paper
results = assistant.process_paper(
    paper_source="https://arxiv.org/abs/2301.00001",
    run_experiments=True,
    max_iterations=3
)

# Access results
print(results['summary'].key_contributions)
print(results['analysis'].summary)
print(results['suggestions'])
```

## What Happens When You Process a Paper?

1. **Paper Reading**: Downloads and parses the PDF
2. **Analysis**: Extracts methods, datasets, experiments using LLM
3. **Code Generation**: Creates Python experiment code
4. **Execution**: Runs experiments in isolated environment
5. **Analysis**: Evaluates results and compares to paper
6. **Refinement**: Iteratively improves based on results
7. **Suggestions**: Provides recommendations for improvement

## Output

All outputs are saved in:

- `papers/` - Downloaded papers
- `experiments/` - Generated code and results
  - `<experiment_name>/`
    - `experiment.py` - Generated experiment code
    - `requirements.txt` - Dependencies
    - `config.json` - Experiment configuration
    - `results.json` - Execution results
    - `outputs/` - Generated artifacts (models, plots, etc.)
- `logs/` - Execution logs

## Example Output Structure

```
experiments/
├── attention_is_all_you_need/
│   ├── experiment.py
│   ├── requirements.txt
│   ├── config.json
│   ├── results.json
│   └── outputs/
│       ├── metrics.json
│       ├── model.pth
│       └── plots/
└── attention_is_all_you_need_var1/
    └── ...
```

## Tips

1. **Start small**: Begin with `--no-experiments` to just analyze papers
2. **Check generated code**: Review `experiments/<name>/experiment.py` before running
3. **Adjust timeouts**: Increase `experiments.timeout` in config for long training runs
4. **Use local LLMs**: Set `llm.provider: "ollama"` for privacy/cost savings
5. **Monitor costs**: Set `safety.max_cost_per_run` to limit API spending

## Troubleshooting

**ImportError**: Install missing packages with `pip install -r requirements.txt`

**API Key Error**: Set `OPENAI_API_KEY` environment variable or add to `config.yaml`

**PDF Parsing Error**: Some PDFs are hard to parse. Try a different paper or check PDF quality

**Experiment Timeout**: Increase `experiments.timeout` in config.yaml

**Out of Memory**: Reduce `experiments.resources.max_memory` or run smaller experiments

## Next Steps

- Check `examples/basic_usage.py` for more examples
- Read `examples/advanced_usage.py` for advanced features
- See main `README.md` for architecture details
- Customize `config.yaml` for your needs

## Support

- Documentation: See README.md
- Issues: Create a GitHub issue
- Examples: Check `examples/` directory
