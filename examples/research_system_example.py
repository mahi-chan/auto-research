"""Example: Using the End-to-End Research System"""

import sys
sys.path.insert(0, '../src')

from research_system.research_orchestrator import ResearchOrchestrator

print("="*70)
print("Example: Autonomous Research System")
print("="*70)

# Initialize the research system
orchestrator = ResearchOrchestrator(config_path="../config.yaml")

# Example 1: Generate research proposal only (fast and cheap)
print("\n" + "="*70)
print("Example 1: Generate Research Proposal (No Experiments)")
print("="*70 + "\n")

results = orchestrator.conduct_research(
    topic="efficient attention mechanisms for long-context transformers",
    output_dir="../research_projects/example_proposal_only",
    skip_experiments=True  # Don't run experiments
)

print("\n📋 Results:")
print(f"  - Proposal: {results['proposal'].title}")
print(f"  - Papers analyzed: {len(results['literature_survey'].papers)}")
print(f"  - Research gaps found: {len(results['gap_analysis'].gaps)}")
print(f"  - Output directory: {results['output_dir']}")

print("\n✅ Proposal generated! Check the output directory for:")
print("  - Literature review")
print("  - Gap analysis")
print("  - Research proposals")
print("  - Experiment designs")


# Example 2: Complete research with experiments
print("\n" + "="*70)
print("Example 2: Complete Research Project (With Experiments)")
print("="*70 + "\n")
print("⚠️  WARNING: This will actually run experiments and may take a while!")
print("⚠️  Comment this section out if you just want to see Example 1\n")

# Uncomment to run complete research:
"""
results = orchestrator.conduct_research(
    topic="few-shot learning for image classification",
    output_dir="../research_projects/example_complete",
    skip_experiments=False  # Run experiments!
)

print("\n📊 Complete Results:")
print(f"  - Proposal: {results['proposal'].title}")
print(f"  - Experiments run: {len(results['experiment_results'])}")
print(f"  - Paper path: {results['paper_path']}")
print(f"  - Output directory: {results['output_dir']}")

# Check experiment results
for exp_name, exp_result in results['experiment_results'].items():
    status = "✓" if exp_result['success'] else "✗"
    print(f"  - {status} {exp_name}")
    if exp_result.get('metrics'):
        for metric, value in exp_result['metrics'].items():
            print(f"      {metric}: {value}")
"""

print("\n" + "="*70)
print("Example complete! Check research_projects/ for outputs")
print("="*70)
