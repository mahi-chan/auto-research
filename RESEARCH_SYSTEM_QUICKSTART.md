## Quick Start: End-to-End Research System

This system takes a **research topic** and produces a **complete research paper** with experiments!

### What It Does

```
Your Research Topic
        ↓
📚 Searches and analyzes papers
        ↓
🎯 Identifies research gaps
        ↓
💡 Proposes novel research
        ↓
🧪 Designs experiments
        ↓
💻 Generates code
        ↓
🚀 Runs experiments
        ↓
📊 Analyzes results
        ↓
📝 Writes complete paper
        ↓
✅ Reviews and refines
        ↓
Complete Research Paper!
```

### Installation

```bash
# Install dependencies (if not already done)
pip install -r requirements.txt

# Set your API key
export OPENAI_API_KEY="your-key-here"
```

### Basic Usage

**Run a complete research project:**

```bash
python src/research_system_cli.py "improving few-shot learning for vision transformers"
```

This will:
1. Search for relevant papers on ArXiv
2. Analyze them and find research gaps
3. Generate a novel research proposal
4. Design and implement experiments
5. Run the experiments
6. Write a complete research paper

**Just generate a proposal (no experiments):**

```bash
python src/research_system_cli.py "graph neural networks for drug discovery" --skip-experiments
```

This is **much faster** and cheaper - perfect for exploring ideas!

### Output Structure

```
research_projects/your_topic_20250112_143022/
├── 01_literature/
│   ├── papers/                    # Downloaded papers
│   ├── literature_survey.json     # Structured data
│   └── literature_review.md       # Readable report
├── 02_gaps/
│   ├── gap_analysis.json
│   └── gap_analysis_report.md
├── 03_proposals/
│   ├── proposals.json
│   ├── proposal_1.md
│   ├── proposal_2.md
│   └── selected_proposal.json     # The chosen one
├── 04_experiments_design/
│   ├── experiment_plans.json
│   └── experiment_design.md
├── 05_implementation/
│   ├── main_experiment/
│   │   ├── experiment.py          # Generated code!
│   │   ├── requirements.txt
│   │   └── config.json
│   └── ablation_1/
│       └── ...
├── 06_results/
│   ├── main_experiment/
│   │   └── results.json           # Experiment results
│   └── ...
├── 07_analysis/
│   └── analysis_report.md
├── 08_paper/
│   └── paper.md                   # Your research paper!
└── README.md                      # Project summary
```

### Example Commands

**Computer Vision Research:**
```bash
python src/research_system_cli.py "efficient attention mechanisms for video understanding"
```

**NLP Research:**
```bash
python src/research_system_cli.py "multilingual models for low-resource languages"
```

**General ML:**
```bash
python src/research_system_cli.py "meta-learning for fast adaptation" --max-papers 20
```

**Proposal Only (Fast!):**
```bash
python src/research_system_cli.py "reinforcement learning for robotics" --skip-experiments
```

### Python API

For more control, use the Python API:

```python
from src.research_system.research_orchestrator import ResearchOrchestrator

# Initialize
system = ResearchOrchestrator(config_path="config.yaml")

# Run complete research
results = system.conduct_research(
    topic="few-shot learning for medical imaging",
    skip_experiments=False
)

# Access outputs
print(f"Proposal: {results['proposal'].title}")
print(f"Output: {results['output_dir']}")
print(f"Paper: {results['paper_path']}")
```

### What You Get

#### 1. Literature Review
- Comprehensive survey of 10-20 papers
- Identified trends and SOTA methods
- Research gaps and opportunities

#### 2. Novel Proposal
- Original research idea
- Clear methodology
- Expected contributions
- Detailed experiment plan

#### 3. Implementation
- Complete working code
- Ready to run experiments
- Proper logging and tracking

#### 4. Results (if experiments run)
- Experimental findings
- Comparison to baselines
- Visualizations and tables

#### 5. Research Paper
- Complete paper draft
- Introduction, methods, results, conclusions
- Ready for review and submission

### Cost & Time Estimates

**Proposal Only (--skip-experiments):**
- Time: 10-20 minutes
- Cost: $2-5 (API calls)
- Output: Literature review + research proposal

**Complete Research:**
- Time: 1-4 hours (depending on experiments)
- Cost: $10-30 (API calls + compute)
- Output: Full research paper with results

### Tips

1. **Start with --skip-experiments** to see the proposal before committing to experiments
2. **Review generated code** in `05_implementation/` before trusting results
3. **Use specific topics** - "improving X for Y" works better than just "X"
4. **Check paper quality** - AI-generated papers need human review!
5. **Adjust config.yaml** to control behavior (max papers, experiment timeouts, etc.)

### Limitations

- Best for **computational research** (ML, algorithms, etc.)
- Generated papers need **human review** before publication
- Experiments require **significant compute** (GPU recommended)
- Limited to **existing knowledge** (LLM training cutoff)
- Some experiments may **fail** - that's normal!

### Troubleshooting

**"Error initializing system"**
- Check that `config.yaml` exists
- Set `OPENAI_API_KEY` environment variable

**"Failed to analyze papers"**
- Some papers can't be parsed - this is normal
- System will continue with successfully parsed papers

**"Experiment failed"**
- Check logs in `06_results/<experiment>/`
- Some experiments need more time/resources
- You can manually run the code in `05_implementation/`

**"Out of memory"**
- Reduce batch size in generated experiments
- Use CPU instead of GPU (slower but works)
- Increase timeout in `config.yaml`

### What's Next?

1. Run your first research project:
   ```bash
   python src/research_system_cli.py "your topic here" --skip-experiments
   ```

2. Review the generated proposal in `research_projects/*/03_proposals/`

3. If you like it, run with experiments:
   ```bash
   python src/research_system_cli.py "your topic here"
   ```

4. Review and refine the generated paper

5. Publish your research! 🎉

---

**Ready to automate your research? Let's go! 🚀**
