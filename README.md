# Auto-Research: Autonomous AI Research Assistant

An autonomous AI research assistant that handles the complete research loop for academic and scientific tasks, particularly in machine learning and data science.

## Features

- **Paper Reading & Parsing**: Automatically fetch and parse papers from ArXiv, local PDFs, and other sources
- **Intelligent Summarization**: Extract methods, datasets, results, and key insights from papers
- **Code Generation**: Generate experiment code based on paper methods and user decisions
- **Experiment Runner**: Execute tests and training runs in sandboxed environments
- **Result Logging**: Track all experiments with detailed logs and metrics
- **Self-Refinement**: Automatically refine datasets and approaches based on results
- **Decision Support**: Provide suggestions and improvements on research decisions

## Architecture

```
auto-research/
├── src/
│   ├── agents/              # Core agent modules
│   │   ├── paper_reader.py  # Paper fetching and parsing
│   │   ├── summarizer.py    # Summarization and extraction
│   │   ├── code_generator.py # Experiment code generation
│   │   ├── experiment_runner.py # Execution engine
│   │   ├── result_analyzer.py # Result analysis and logging
│   │   └── suggestion_engine.py # Decision support
│   ├── utils/              # Utilities
│   │   ├── llm_client.py   # LLM integration (OpenAI/local)
│   │   ├── arxiv_client.py # ArXiv API wrapper
│   │   └── sandbox.py      # Sandboxed execution
│   └── main.py            # Main orchestration
├── experiments/           # Generated experiments
├── logs/                 # Experiment logs
├── papers/               # Downloaded papers
├── config.yaml           # Configuration
├── requirements.txt      # Dependencies
└── README.md            # This file
```

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd auto-research

# Install dependencies
pip install -r requirements.txt

# Configure (add your API keys)
cp config.yaml.example config.yaml
# Edit config.yaml with your settings
```

## Usage

### Basic Research Loop

```bash
# Run with ArXiv paper
python src/main.py --paper-url "https://arxiv.org/abs/2301.00001"

# Run with local PDF
python src/main.py --paper-path "papers/paper.pdf"

# Interactive mode
python src/main.py --interactive
```

### Advanced Usage

```python
from src.agents import ResearchAssistant

# Initialize assistant
assistant = ResearchAssistant(config_path="config.yaml")

# Process a paper
results = assistant.process_paper(
    paper_url="https://arxiv.org/abs/2301.00001",
    run_experiments=True,
    max_iterations=5
)

# Get suggestions
suggestions = assistant.suggest_improvements(results)
```

## Configuration

Edit `config.yaml` to customize:

- LLM provider (OpenAI, Anthropic, local models via Ollama)
- Experiment settings (timeout, resources, sandbox)
- Logging preferences
- Auto-refinement parameters

## Inspired By

This project draws inspiration from:
- **The AI Scientist** (Sakana AI): Full automation for ML research
- **Asta** (Allen Institute for AI): Scientific AI agent platform
- **GPT-Researcher**: Deep research automation
- **Local Deep Research**: Self-hosted research agents

## License

MIT License

## Contributing

Contributions welcome! Please see CONTRIBUTING.md for guidelines.
