# Auto-Research: Autonomous AI Research System

A comprehensive AI system that automates the entire research process - from topic to published paper.

## 🌟 Two Powerful Systems in One

### 1. **End-to-End Research System** (NEW! ⭐)
Generate **original research** from just a topic:
- 📚 Conducts literature surveys
- 🎯 Identifies research gaps
- 💡 Proposes novel research
- 🧪 Designs and runs experiments
- 📊 Analyzes results
- 📝 Writes complete research papers

**Quick Start:**
```bash
python src/research_system_cli.py "improving few-shot learning for transformers"
```

### 2. **Paper Reproduction System**
Reproduce **existing research** from papers:
- 📄 Reads research papers (ArXiv, PDF)
- 🔍 Extracts methods and datasets
- 💻 Generates experiment code
- 🚀 Runs experiments
- 📈 Compares to paper's results
- ✨ Suggests improvements

**Quick Start:**
```bash
python src/main.py --paper-url "https://arxiv.org/abs/2301.00001"
```

---

## 🚀 Quick Installation

```bash
# Clone repository
git clone <repo-url>
cd auto-research

# Install dependencies
pip install -r requirements.txt

# Set API key
export OPENAI_API_KEY="your-key-here"

# Run your first research project!
python src/research_system_cli.py "your research topic" --skip-experiments
```

---

## 📖 Documentation

- **[End-to-End Research System Guide](RESEARCH_SYSTEM_QUICKSTART.md)** - Generate original research
- **[Paper Reproduction Guide](QUICKSTART.md)** - Reproduce existing papers
- **[Examples](examples/)** - Code examples for both systems
- **[Contributing](CONTRIBUTING.md)** - How to contribute

---

## 💡 Use Cases

### Use Case 1: Exploring New Research Ideas
```bash
# Generate research proposal in 10 minutes
python src/research_system_cli.py \
    "efficient video understanding with transformers" \
    --skip-experiments

# Output: Literature review + novel research proposal + experiment plan
```

### Use Case 2: Complete Research Project
```bash
# Full research paper with experiments in 2-4 hours
python src/research_system_cli.py \
    "meta-learning for fast adaptation"

# Output: Complete paper with code, results, and analysis
```

### Use Case 3: Reproduce & Improve Papers
```bash
# Reproduce a paper and get improvement suggestions
python src/main.py \
    --paper-url "https://arxiv.org/abs/2301.00001" \
    --max-iterations 5

# Output: Reproduced results + improvement suggestions + refined experiments
```

---

## 🏗️ Architecture

### End-to-End Research System

```
Research Topic → Literature Survey → Gap Analysis → Proposal Generation
                                                          ↓
    Paper Writer ← Result Analysis ← Execution ← Implementation ← Experiment Design
         ↓
    Final Paper
```

**Agents:**
- `LiteratureSurveyAgent` - Searches and analyzes papers
- `GapAnalysisAgent` - Identifies research opportunities
- `ProposalAgent` - Generates novel research proposals
- `ExperimentDesignAgent` - Designs experiments
- `ImplementationAgent` - Generates code
- `ExecutionAgent` - Runs experiments
- `AnalysisAgent` - Analyzes results
- `PaperWriterAgent` - Writes research papers
- `ReviewAgent` - Reviews and refines

### Paper Reproduction System

```
Paper (PDF/ArXiv) → Reader → Summarizer → Code Generator → Experiment Runner
                                                                ↓
                    Suggestion Engine ← Result Analyzer ← Results
```

---

## 📊 What You Get

### End-to-End Research System

```
research_projects/your_topic/
├── 01_literature/
│   ├── literature_review.md       # Comprehensive survey
│   └── papers/                    # Downloaded papers
├── 02_gaps/
│   └── gap_analysis_report.md     # Research opportunities
├── 03_proposals/
│   ├── proposal_1.md              # Research proposals
│   └── selected_proposal.json     # Chosen direction
├── 04_experiments_design/
│   └── experiment_design.md       # Detailed plans
├── 05_implementation/
│   └── main_experiment/
│       ├── experiment.py          # Generated code
│       └── requirements.txt
├── 06_results/
│   └── results.json               # Experiment results
├── 07_analysis/
│   └── analysis_report.md         # Insights
└── 08_paper/
    └── paper.md                   # Complete paper!
```

### Paper Reproduction System

```
experiments/paper_name/
├── experiment.py          # Generated code
├── requirements.txt       # Dependencies
├── config.json           # Configuration
├── results.json          # Experiment results
└── outputs/              # Models, plots, etc.
```

---

## ⚡ Examples

### Generate Research Proposal
```bash
# Fast: 10-15 minutes, ~$3
python src/research_system_cli.py \
    "graph neural networks for drug discovery" \
    --skip-experiments
```

### Complete Research Project
```bash
# Thorough: 2-4 hours, ~$15-30
python src/research_system_cli.py \
    "efficient transformers for long sequences"
```

### Reproduce a Paper
```bash
# Reproduce: 30-60 minutes
python src/main.py \
    --paper-url "https://arxiv.org/abs/1706.03762"
```

### Interactive Mode
```bash
# Interactive exploration
python src/main.py --interactive
```

---

## 🎯 Key Features

✅ **Fully Autonomous** - Minimal human intervention required
✅ **Multi-Agent System** - Specialized agents for each task
✅ **LLM-Powered** - Uses GPT-4, Claude, or local models
✅ **End-to-End** - From topic to complete paper
✅ **Reproducible** - Generated code includes random seeds
✅ **Iterative Refinement** - Automatically improves results
✅ **Multiple LLM Providers** - OpenAI, Anthropic, Ollama
✅ **Sandboxed Execution** - Safe experiment running
✅ **Comprehensive Logging** - Track everything

---

## 🔧 Configuration

Edit `config.yaml`:

```yaml
# LLM Settings
llm:
  provider: "openai"
  model: "gpt-4-turbo-preview"
  api_key: "your-key"

# Research Settings
literature_survey:
  max_papers: 15

proposal:
  num_ideas: 3

experiments:
  timeout: 3600
  gpu_enabled: true

# Safety
safety:
  max_cost_per_run: 50.0
```

---

## 📚 Inspired By

- **[The AI Scientist](https://github.com/SakanaAI/AI-Scientist)** (Sakana AI) - End-to-end research automation
- **[Asta](https://allenai.org/asta)** (Allen Institute) - Scientific AI agents
- **[GPT-Researcher](https://github.com/assafelovic/gpt-researcher)** - Automated research
- **[AutoGPT](https://github.com/Significant-Gravitas/AutoGPT)** - Autonomous agents

---

## ⚠️ Important Notes

### This System Can:
- Generate novel research proposals ✅
- Design and run experiments ✅
- Write research paper drafts ✅
- Compare to existing work ✅
- Suggest improvements ✅

### This System Cannot (Yet):
- Replace human researchers ❌
- Guarantee correct results ❌
- Run infinite experiments ❌
- Submit papers automatically ❌
- Understand all domains perfectly ❌

### You Should:
- Review generated proposals ✅
- Check experiment code ✅
- Verify results ✅
- Edit papers before submission ✅
- Understand the limitations ✅

---

## 💰 Cost Estimates

| Mode | Time | API Cost | Total |
|------|------|----------|-------|
| Proposal Only | 10-20 min | $2-5 | $2-5 |
| With Experiments | 1-4 hours | $10-30 | $10-30 |
| Paper Reproduction | 30-60 min | $5-10 | $5-10 |

*Costs are for API calls (OpenAI GPT-4). Using local LLMs is free but slower.*

---

## 🤝 Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

Priority areas:
- Better paper writing (LaTeX support)
- More domain-specific agents
- Improved experiment execution
- Additional LLM providers
- Web interface

---

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

---

## 🎓 Citation

If you use this system in your research, please cite:

```bibtex
@software{auto_research_2025,
  title = {Auto-Research: Autonomous AI Research System},
  year = {2025},
  url = {https://github.com/yourusername/auto-research}
}
```

---

## 🆘 Support

- **Documentation**: See QUICKSTART guides
- **Examples**: Check `examples/` directory
- **Issues**: Open a GitHub issue
- **Discussions**: Start a discussion thread

---

**Ready to automate your research? Start here:**

```bash
# For original research
python src/research_system_cli.py "your research topic" --skip-experiments

# For reproducing papers
python src/main.py --paper-url "https://arxiv.org/abs/XXXX.XXXXX"
```

**Let's advance science together! 🚀🔬**
