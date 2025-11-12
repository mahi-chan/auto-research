"""Advanced usage examples for Auto-Research"""

import sys
sys.path.insert(0, '../src')

from main import ResearchAssistant
from agents.code_generator import CodeGenerator
from agents.suggestion_engine import SuggestionEngine
from utils.llm_client import LLMClient
import yaml

# Load config
with open("../config.yaml") as f:
    config = yaml.safe_load(f)

# Initialize components individually for more control
llm = LLMClient(config["llm"])
assistant = ResearchAssistant(config_path="../config.yaml")


# Example 1: Generate experiment variations
print("=" * 60)
print("Example 1: Generate multiple experiment variations")
print("=" * 60)

# Process paper
results = assistant.process_paper(
    paper_source="https://arxiv.org/abs/2301.00001",
    run_experiments=False
)

# Generate base experiment
experiment = results['experiment']

# Define variations to try
variations = [
    {"training": {"learning_rate": 0.001, "batch_size": 32}},
    {"training": {"learning_rate": 0.0001, "batch_size": 64}},
    {"training": {"learning_rate": 0.01, "batch_size": 16}},
]

# Generate variations
code_gen = CodeGenerator(config["code_generation"], llm)
varied_experiments = code_gen.generate_variations(experiment, variations)

print(f"Generated {len(varied_experiments)} experiment variations")

# Run all variations
for exp in varied_experiments:
    result = assistant.experiment_runner.run_experiment(exp)
    print(f"Experiment {exp.name}: {'✓' if result.success else '✗'}")


# Example 2: Custom decision review
print("\n" + "=" * 60)
print("Example 2: Get feedback on research decisions")
print("=" * 60)

suggestion_engine = SuggestionEngine(config["suggestions"], llm)

# Define a research decision
my_decision = {
    "choice": "Use ResNet-50 as base architecture",
    "reasoning": "It's a proven architecture with good performance",
    "alternatives_considered": ["VGG16", "EfficientNet"],
    "expected_outcome": "Good baseline performance"
}

# Get feedback
review = suggestion_engine.review_user_decision(
    decision=my_decision,
    paper_summary=results['summary'],
    context="Building image classification model for medical images"
)

print("Decision Review:")
print(f"Assessment: {review['assessment']}")
print(f"Strengths: {review['strengths']}")
print(f"Issues: {review['issues']}")
print(f"Recommendations: {review['recommendations']}")


# Example 3: Search and batch process papers
print("\n" + "=" * 60)
print("Example 3: Search and batch process papers")
print("=" * 60)

from utils.arxiv_client import ArxivClient

arxiv = ArxivClient()

# Search for papers on a topic
papers = arxiv.search_papers(
    query="machine learning interpretability",
    max_results=5,
    sort_by="relevance"
)

# Process each paper (analysis only to save time)
summaries = []
for paper in papers:
    print(f"\nProcessing: {paper['title'][:60]}...")

    result = assistant.process_paper(
        paper_source=paper['arxiv_url'],
        run_experiments=False
    )

    summaries.append({
        'title': paper['title'],
        'summary': result['summary'],
        'suggestions': result['suggestions']
    })

print(f"\nProcessed {len(summaries)} papers")

# Compare key contributions across papers
print("\nKey contributions comparison:")
for i, s in enumerate(summaries, 1):
    print(f"\n{i}. {s['title'][:60]}")
    for contrib in s['summary'].key_contributions[:2]:
        print(f"   - {contrib}")


# Example 4: Iterative refinement with custom metrics
print("\n" + "=" * 60)
print("Example 4: Custom refinement loop")
print("=" * 60)

# Process paper and get initial experiment
results = assistant.process_paper(
    paper_source="https://arxiv.org/abs/2301.00001",
    run_experiments=True,
    max_iterations=1  # Just one initial run
)

# Custom refinement loop
max_custom_iterations = 3
best_metric = 0
best_config = None

for i in range(max_custom_iterations):
    print(f"\nIteration {i+1}/{max_custom_iterations}")

    # Get current best metric (example: accuracy)
    current_metric = results['results'][-1].metrics.get('accuracy', 0)

    if current_metric > best_metric:
        best_metric = current_metric
        best_config = results['experiment'].config

    print(f"Current accuracy: {current_metric:.4f}")
    print(f"Best accuracy: {best_metric:.4f}")

    # Define custom refinement based on domain knowledge
    if current_metric < 0.7:
        # Low performance - try more aggressive changes
        refinement = {
            "training": {
                "learning_rate": 0.01,
                "epochs": 200
            }
        }
    else:
        # Fine-tune
        refinement = {
            "training": {
                "learning_rate": 0.0001,
                "epochs": 300
            }
        }

    # Run with refinement
    new_result = assistant.experiment_runner.run_experiment(
        results['experiment'],
        override_config=refinement
    )

    results['results'].append(new_result)

print(f"\nBest configuration achieved {best_metric:.4f} accuracy")
