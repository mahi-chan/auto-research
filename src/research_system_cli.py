"""CLI for end-to-end research system"""

import argparse
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))

from research_system.research_orchestrator import ResearchOrchestrator


def main():
    parser = argparse.ArgumentParser(
        description="Autonomous Research System - Conduct complete research projects from a topic"
    )

    parser.add_argument(
        "topic",
        help="Research topic (e.g., 'improving transformer efficiency')"
    )

    parser.add_argument(
        "--output-dir",
        help="Output directory for research project"
    )

    parser.add_argument(
        "--max-papers",
        type=int,
        default=15,
        help="Maximum number of papers to analyze (default: 15)"
    )

    parser.add_argument(
        "--skip-experiments",
        action="store_true",
        help="Skip running experiments (proposal only)"
    )

    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Path to configuration file (default: config.yaml)"
    )

    args = parser.parse_args()

    # Initialize system
    print("Initializing research system...")
    try:
        orchestrator = ResearchOrchestrator(config_path=args.config)
    except Exception as e:
        print(f"Error initializing system: {e}")
        print("\nMake sure:")
        print("1. config.yaml exists (or specify --config)")
        print("2. Your API key is set (OPENAI_API_KEY environment variable)")
        sys.exit(1)

    # Conduct research
    results = orchestrator.conduct_research(
        topic=args.topic,
        output_dir=args.output_dir,
        max_papers=args.max_papers,
        skip_experiments=args.skip_experiments
    )

    if "error" in results:
        print(f"\n❌ Research failed: {results['error']}")
        sys.exit(1)

    print(f"\n✅ Research complete! Check: {results['output_dir']}")


if __name__ == "__main__":
    main()
