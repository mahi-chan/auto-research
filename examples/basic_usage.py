"""Basic usage example for Auto-Research"""

import sys
sys.path.insert(0, '../src')

from main import ResearchAssistant

# Initialize the research assistant
assistant = ResearchAssistant(config_path="../config.yaml")

# Example 1: Process a paper from ArXiv (analysis only)
print("=" * 60)
print("Example 1: Analyze a paper without running experiments")
print("=" * 60)

results = assistant.process_paper(
    paper_source="https://arxiv.org/abs/2301.00001",  # Replace with actual paper
    run_experiments=False  # Just analyze, don't run experiments
)

print(f"\nPaper: {results['summary'].title}")
print(f"Key contributions: {len(results['summary'].key_contributions)}")
print(f"Suggestions generated: {len(results['suggestions'])}")


# Example 2: Full research loop with experiments
print("\n" + "=" * 60)
print("Example 2: Full research loop with experiments")
print("=" * 60)

results = assistant.process_paper(
    paper_source="https://arxiv.org/abs/2301.00001",
    run_experiments=True,
    max_iterations=3  # Run up to 3 refinement iterations
)

print(f"\nExperiments run: {len(results['results'])}")
print(f"Final analysis: {results['analysis'].summary}")


# Example 3: Process a local PDF
print("\n" + "=" * 60)
print("Example 3: Process a local PDF")
print("=" * 60)

results = assistant.process_paper(
    paper_source="../papers/my_paper.pdf",
    source_type="pdf",
    run_experiments=True
)
