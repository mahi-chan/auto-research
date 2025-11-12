"""Literature Survey Agent - Finds and analyzes relevant papers"""

import json
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass, asdict

import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

from utils.arxiv_client import ArxivClient
from utils.llm_client import LLMClient
from agents.paper_reader import PaperReader
from agents.summarizer import Summarizer


@dataclass
class LiteratureSurvey:
    """Results of literature survey"""
    topic: str
    papers: List[Dict[str, Any]]
    trends: List[str]
    sota_methods: List[Dict[str, Any]]
    common_datasets: List[str]
    research_gaps: List[str]
    summary: str


class LiteratureSurveyAgent:
    """Agent for conducting literature surveys"""

    def __init__(self, config: Dict[str, Any], llm_client: LLMClient):
        self.config = config
        self.llm = llm_client
        self.arxiv = ArxivClient()
        self.paper_reader = PaperReader(config.get("papers", {}))
        self.summarizer = Summarizer(config.get("summarization", {}), llm_client)
        self.max_papers = config.get("literature_survey", {}).get("max_papers", 20)

    def conduct_survey(
        self,
        topic: str,
        output_dir: Path
    ) -> LiteratureSurvey:
        """Conduct complete literature survey on a topic"""

        print(f"\n{'='*60}")
        print(f"LITERATURE SURVEY: {topic}")
        print(f"{'='*60}\n")

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        # Step 1: Generate search queries
        print("📝 Generating search queries...")
        queries = self._generate_search_queries(topic)
        print(f"Generated {len(queries)} search queries\n")

        # Step 2: Search for papers
        print("🔍 Searching for papers...")
        all_papers = []
        for query in queries:
            papers = self.arxiv.search_papers(
                query=query,
                max_results=self.max_papers // len(queries),
                sort_by="relevance"
            )
            all_papers.extend(papers)
            print(f"  Found {len(papers)} papers for: {query}")

        # Deduplicate by arxiv_id
        seen = set()
        unique_papers = []
        for paper in all_papers:
            if paper['arxiv_id'] not in seen:
                seen.add(paper['arxiv_id'])
                unique_papers.append(paper)

        print(f"\n✓ Total unique papers found: {len(unique_papers)}\n")

        # Step 3: Download and analyze papers
        print("📥 Downloading and analyzing papers...")
        analyzed_papers = []

        for i, paper_meta in enumerate(unique_papers[:self.max_papers], 1):
            print(f"  [{i}/{min(len(unique_papers), self.max_papers)}] {paper_meta['title'][:60]}...")

            try:
                # Download paper
                metadata = self.arxiv.fetch_paper(paper_meta['arxiv_id'])

                # Read and analyze
                paper = self.paper_reader.read_paper(
                    metadata['pdf_path'],
                    source_type="pdf"
                )

                summary = self.summarizer.summarize(paper)

                analyzed_papers.append({
                    "metadata": metadata,
                    "summary": asdict(summary)
                })

            except Exception as e:
                print(f"    ⚠ Failed to analyze: {e}")
                continue

        print(f"\n✓ Successfully analyzed {len(analyzed_papers)} papers\n")

        # Step 4: Synthesize findings
        print("🔬 Synthesizing findings...")
        synthesis = self._synthesize_literature(topic, analyzed_papers)

        # Step 5: Create survey report
        survey = LiteratureSurvey(
            topic=topic,
            papers=analyzed_papers,
            trends=synthesis['trends'],
            sota_methods=synthesis['sota_methods'],
            common_datasets=synthesis['common_datasets'],
            research_gaps=synthesis['research_gaps'],
            summary=synthesis['summary']
        )

        # Save results
        self._save_survey(survey, output_dir)

        print(f"✓ Literature survey complete!\n")
        print(f"  Papers analyzed: {len(analyzed_papers)}")
        print(f"  Trends identified: {len(survey.trends)}")
        print(f"  Research gaps: {len(survey.research_gaps)}\n")

        return survey

    def _generate_search_queries(self, topic: str) -> List[str]:
        """Generate diverse search queries for the topic"""

        prompt = f"""Generate 3-5 effective search queries for finding research papers on this topic:

Topic: {topic}

The queries should:
- Cover different aspects of the topic
- Use varied terminology
- Include both broad and specific queries
- Target recent research (last 2-3 years)

Return as JSON array: ["query1", "query2", ...]"""

        result = self.llm.generate_structured(
            prompt,
            schema={"queries": ["string"]}
        )

        return result.get("queries", [topic])

    def _synthesize_literature(
        self,
        topic: str,
        papers: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Synthesize findings from analyzed papers"""

        # Prepare paper data for LLM
        papers_summary = []
        for paper in papers:
            papers_summary.append({
                "title": paper["summary"]["title"],
                "contributions": paper["summary"]["key_contributions"],
                "methods": paper["summary"]["methods"],
                "datasets": paper["summary"]["datasets"],
                "results": paper["summary"]["results"],
                "limitations": paper["summary"]["limitations"]
            })

        prompt = f"""Analyze these research papers and synthesize findings:

Topic: {topic}

Papers:
{json.dumps(papers_summary, indent=2)}

Provide:
1. Key trends and patterns across papers
2. State-of-the-art methods and their performance
3. Commonly used datasets and benchmarks
4. Research gaps and unexplored areas
5. Overall summary of the field

Be specific and cite papers when mentioning findings."""

        schema = {
            "trends": ["string"],
            "sota_methods": [{"name": "string", "description": "string", "performance": "string"}],
            "common_datasets": ["string"],
            "research_gaps": ["string"],
            "summary": "string"
        }

        synthesis = self.llm.generate_structured(prompt, schema=schema)
        return synthesis

    def _save_survey(self, survey: LiteratureSurvey, output_dir: Path):
        """Save survey results"""

        # Save JSON
        survey_file = output_dir / "literature_survey.json"
        survey_file.write_text(json.dumps(asdict(survey), indent=2))

        # Save readable report
        report = self._generate_report(survey)
        report_file = output_dir / "literature_review.md"
        report_file.write_text(report)

    def _generate_report(self, survey: LiteratureSurvey) -> str:
        """Generate human-readable survey report"""

        report = f"""# Literature Survey: {survey.topic}

## Overview

{survey.summary}

## Key Trends

"""
        for i, trend in enumerate(survey.trends, 1):
            report += f"{i}. {trend}\n"

        report += "\n## State-of-the-Art Methods\n\n"
        for method in survey.sota_methods:
            report += f"### {method['name']}\n"
            report += f"{method['description']}\n"
            report += f"**Performance**: {method['performance']}\n\n"

        report += "## Common Datasets\n\n"
        for dataset in survey.common_datasets:
            report += f"- {dataset}\n"

        report += "\n## Research Gaps\n\n"
        for i, gap in enumerate(survey.research_gaps, 1):
            report += f"{i}. {gap}\n"

        report += f"\n## Papers Analyzed ({len(survey.papers)})\n\n"
        for paper in survey.papers:
            title = paper['summary']['title']
            authors = paper['metadata']['authors'][:3]
            report += f"- **{title}** ({', '.join(authors)})\n"

        return report
