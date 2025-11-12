"""Main orchestration module for Auto-Research"""

import argparse
import yaml
import sys
from pathlib import Path
from typing import Optional, Dict, Any
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from utils.llm_client import LLMClient
from utils.arxiv_client import ArxivClient
from agents.paper_reader import PaperReader
from agents.summarizer import Summarizer
from agents.code_generator import CodeGenerator
from agents.experiment_runner import ExperimentRunner
from agents.result_analyzer import ResultAnalyzer
from agents.suggestion_engine import SuggestionEngine


console = Console()


class ResearchAssistant:
    """Main autonomous research assistant orchestrator"""

    def __init__(self, config_path: str = "config.yaml"):
        """Initialize research assistant with configuration"""

        # Load config
        config_file = Path(config_path)
        if not config_file.exists():
            console.print(f"[red]Config file not found: {config_path}[/red]")
            console.print("Please create config.yaml from config.yaml.example")
            sys.exit(1)

        with open(config_file) as f:
            self.config = yaml.safe_load(f)

        # Initialize components
        console.print("[cyan]Initializing research assistant...[/cyan]")

        self.llm = LLMClient(self.config["llm"])
        self.paper_reader = PaperReader(self.config["papers"])
        self.summarizer = Summarizer(self.config["summarization"], self.llm)
        self.code_generator = CodeGenerator(self.config["code_generation"], self.llm)
        self.experiment_runner = ExperimentRunner(self.config["experiments"])
        self.result_analyzer = ResultAnalyzer(self.config["analysis"], self.llm)
        self.suggestion_engine = SuggestionEngine(self.config["suggestions"], self.llm)

        console.print("[green]✓ Research assistant initialized[/green]\n")

    def process_paper(
        self,
        paper_source: str,
        source_type: str = "auto",
        run_experiments: bool = True,
        max_iterations: int = 5
    ) -> Dict[str, Any]:
        """Complete research loop for a paper"""

        console.print(f"[bold cyan]Processing paper: {paper_source}[/bold cyan]\n")

        # Step 1: Read paper
        console.print("[yellow]Step 1: Reading paper...[/yellow]")
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}")) as progress:
            task = progress.add_task("Reading and parsing PDF...", total=None)
            paper = self.paper_reader.read_paper(paper_source, source_type)
            progress.update(task, completed=True)

        console.print(f"[green]✓ Paper loaded: {paper.title}[/green]")
        console.print(f"  Authors: {', '.join(paper.authors[:3])}{'...' if len(paper.authors) > 3 else ''}")
        console.print(f"  Sections: {len(paper.sections)}\n")

        # Step 2: Summarize and extract
        console.print("[yellow]Step 2: Analyzing paper...[/yellow]")
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}")) as progress:
            task = progress.add_task("Extracting methods, datasets, and results...", total=None)
            summary = self.summarizer.summarize(paper)
            progress.update(task, completed=True)

        console.print("[green]✓ Paper analyzed[/green]")
        console.print(f"  Key contributions: {len(summary.key_contributions)}")
        console.print(f"  Methods: {len(summary.methods)}")
        console.print(f"  Datasets: {len(summary.datasets)}")
        console.print(f"  Experiments: {len(summary.experiments)}\n")

        # Display summary
        self._display_summary(summary)

        # Step 3: Extract implementation details
        console.print("[yellow]Step 3: Extracting implementation details...[/yellow]")
        impl_details = self.summarizer.extract_implementation_details(summary)
        console.print("[green]✓ Implementation details extracted[/green]\n")

        # Step 4: Generate initial suggestions
        console.print("[yellow]Step 4: Generating initial suggestions...[/yellow]")
        suggestions = self.suggestion_engine.generate_suggestions(summary)
        console.print(f"[green]✓ Generated {len(suggestions)} suggestions[/green]\n")

        if not run_experiments:
            return {
                "paper": paper,
                "summary": summary,
                "implementation_details": impl_details,
                "suggestions": suggestions
            }

        # Step 5: Generate experiment code
        console.print("[yellow]Step 5: Generating experiment code...[/yellow]")
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}")) as progress:
            task = progress.add_task("Generating experiment code...", total=None)
            experiment = self.code_generator.generate_experiment(summary, impl_details)
            progress.update(task, completed=True)

        console.print(f"[green]✓ Experiment code generated: {experiment.name}[/green]")
        console.print(f"  Location: {experiment.output_path}")
        console.print(f"  Requirements: {len(experiment.requirements)} packages\n")

        # Step 6: Run experiment
        console.print("[yellow]Step 6: Running experiment...[/yellow]")
        result = self.experiment_runner.run_experiment(experiment)

        # Step 7: Analyze results
        console.print("[yellow]Step 7: Analyzing results...[/yellow]")
        analysis = self.result_analyzer.analyze_results([result], summary)

        console.print("[cyan]Analysis:[/cyan]")
        console.print(analysis.summary)
        console.print()

        # Step 8: Iterative refinement
        all_results = [result]
        iteration = 1

        while iteration < max_iterations and self.config["refinement"]["enabled"]:
            console.print(f"\n[bold yellow]Iteration {iteration + 1}/{max_iterations}[/bold yellow]")

            # Check if we should continue
            if not self._should_continue_refinement(analysis):
                console.print("[green]Results are satisfactory, stopping refinement.[/green]")
                break

            # Get refinement suggestions
            refinements = self.result_analyzer.suggest_refinements(
                analysis,
                experiment.config
            )

            if not refinements:
                console.print("[yellow]No refinements suggested, stopping.[/yellow]")
                break

            console.print(f"[cyan]Trying {len(refinements)} refinement(s)...[/cyan]")

            # Apply best refinement
            best_refinement = refinements[0]
            console.print(f"  Applying: {best_refinement.get('name', 'Refinement')}")
            console.print(f"  Rationale: {best_refinement.get('rationale', 'N/A')}")

            # Run refined experiment
            refined_result = self.experiment_runner.run_experiment(
                experiment,
                override_config=best_refinement.get('changes', {})
            )

            all_results.append(refined_result)

            # Re-analyze
            analysis = self.result_analyzer.analyze_results(all_results, summary)
            iteration += 1

        # Step 9: Final suggestions
        console.print("\n[yellow]Step 9: Generating final suggestions...[/yellow]")
        final_suggestions = self.suggestion_engine.generate_suggestions(
            summary,
            analysis=analysis
        )

        # Display final report
        self._display_final_report(analysis, final_suggestions)

        return {
            "paper": paper,
            "summary": summary,
            "implementation_details": impl_details,
            "experiment": experiment,
            "results": all_results,
            "analysis": analysis,
            "suggestions": final_suggestions
        }

    def _display_summary(self, summary):
        """Display paper summary"""
        console.print("\n[bold]Paper Summary:[/bold]")
        console.print(f"\n[cyan]Title:[/cyan] {summary.title}")

        if summary.key_contributions:
            console.print("\n[cyan]Key Contributions:[/cyan]")
            for i, contrib in enumerate(summary.key_contributions[:5], 1):
                console.print(f"  {i}. {contrib}")

        if summary.methods:
            console.print("\n[cyan]Methods:[/cyan]")
            for method in summary.methods[:3]:
                console.print(f"  • {method}")

        if summary.datasets:
            console.print("\n[cyan]Datasets:[/cyan]")
            for ds in summary.datasets[:3]:
                console.print(f"  • {ds.get('name', 'Unknown')}: {ds.get('description', '')[:100]}")

        console.print()

    def _display_final_report(self, analysis, suggestions):
        """Display final research report"""
        console.print("\n" + "=" * 60)
        console.print("[bold cyan]FINAL RESEARCH REPORT[/bold cyan]")
        console.print("=" * 60 + "\n")

        console.print("[bold]Performance Summary:[/bold]")
        console.print(analysis.summary)

        if analysis.issues:
            console.print("\n[bold yellow]Identified Issues:[/bold yellow]")
            for issue in analysis.issues:
                console.print(f"  ⚠ {issue}")

        console.print("\n[bold green]Top Recommendations:[/bold green]")
        high_priority = [s for s in suggestions if s.priority == "high"]
        for i, sug in enumerate(high_priority[:5], 1):
            console.print(f"\n{i}. [bold]{sug.title}[/bold]")
            console.print(f"   {sug.description}")

        console.print("\n" + "=" * 60 + "\n")

    def _should_continue_refinement(self, analysis) -> bool:
        """Determine if refinement should continue"""
        # Check if there are critical issues
        if analysis.issues:
            return True

        # Check improvement threshold
        threshold = self.config["refinement"]["improvement_threshold"]
        # Simplified logic - would need more sophisticated comparison
        return len(analysis.recommendations) > 0

    def interactive_mode(self):
        """Run in interactive mode"""
        console.print("[bold cyan]Auto-Research Interactive Mode[/bold cyan]\n")

        while True:
            console.print("\n[yellow]Options:[/yellow]")
            console.print("  1. Process a paper from ArXiv")
            console.print("  2. Process a local PDF")
            console.print("  3. Search ArXiv")
            console.print("  4. Exit")

            choice = input("\nEnter choice (1-4): ").strip()

            if choice == "1":
                url = input("Enter ArXiv URL or ID: ").strip()
                run_exp = input("Run experiments? (y/n): ").strip().lower() == 'y'
                self.process_paper(url, source_type="arxiv", run_experiments=run_exp)

            elif choice == "2":
                path = input("Enter PDF path: ").strip()
                run_exp = input("Run experiments? (y/n): ").strip().lower() == 'y'
                self.process_paper(path, source_type="pdf", run_experiments=run_exp)

            elif choice == "3":
                query = input("Enter search query: ").strip()
                max_results = int(input("Max results (default 10): ").strip() or "10")

                arxiv_client = ArxivClient()
                results = arxiv_client.search_papers(query, max_results=max_results)

                console.print(f"\n[green]Found {len(results)} papers:[/green]\n")
                for i, paper in enumerate(results, 1):
                    console.print(f"{i}. {paper['title']}")
                    console.print(f"   Authors: {', '.join(paper['authors'][:3])}")
                    console.print(f"   ArXiv: {paper['arxiv_id']}\n")

            elif choice == "4":
                console.print("[cyan]Goodbye![/cyan]")
                break

            else:
                console.print("[red]Invalid choice[/red]")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Auto-Research: Autonomous AI Research Assistant"
    )

    parser.add_argument(
        "--config",
        default="config.yaml",
        help="Path to configuration file"
    )

    parser.add_argument(
        "--paper-url",
        help="ArXiv URL or paper URL to process"
    )

    parser.add_argument(
        "--paper-path",
        help="Path to local PDF file"
    )

    parser.add_argument(
        "--no-experiments",
        action="store_true",
        help="Skip running experiments"
    )

    parser.add_argument(
        "--max-iterations",
        type=int,
        default=5,
        help="Maximum refinement iterations"
    )

    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Run in interactive mode"
    )

    args = parser.parse_args()

    # Initialize assistant
    try:
        assistant = ResearchAssistant(config_path=args.config)
    except Exception as e:
        console.print(f"[red]Error initializing assistant: {e}[/red]")
        sys.exit(1)

    # Run mode
    if args.interactive:
        assistant.interactive_mode()

    elif args.paper_url:
        assistant.process_paper(
            args.paper_url,
            source_type="arxiv",
            run_experiments=not args.no_experiments,
            max_iterations=args.max_iterations
        )

    elif args.paper_path:
        assistant.process_paper(
            args.paper_path,
            source_type="pdf",
            run_experiments=not args.no_experiments,
            max_iterations=args.max_iterations
        )

    else:
        parser.print_help()
        console.print("\n[yellow]Tip: Use --interactive for interactive mode[/yellow]")


if __name__ == "__main__":
    main()
