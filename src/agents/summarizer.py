"""Summarization and extraction module"""

import re
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from .paper_reader import Paper
from ..utils.llm_client import LLMClient


@dataclass
class PaperSummary:
    """Structured summary of a paper"""
    title: str
    authors: List[str]
    abstract: str
    key_contributions: List[str]
    methods: List[str]
    datasets: List[Dict[str, str]]
    experiments: List[Dict[str, Any]]
    results: List[str]
    code_availability: Optional[str]
    keywords: List[str]
    limitations: List[str]
    future_work: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class Summarizer:
    """Summarize and extract information from papers"""

    def __init__(self, config: Dict[str, Any], llm_client: LLMClient):
        self.config = config
        self.llm = llm_client
        self.extract_sections = config.get("extract_sections", [
            "abstract", "methods", "experiments", "results", "datasets"
        ])

    def summarize(self, paper: Paper) -> PaperSummary:
        """Generate comprehensive summary of paper"""

        # Extract structured information
        summary_data = self._extract_structured_info(paper)

        return PaperSummary(**summary_data)

    def _extract_structured_info(self, paper: Paper) -> Dict[str, Any]:
        """Extract structured information using LLM"""

        # Prepare paper content (limit length)
        content_preview = self._prepare_content(paper)

        # Define extraction schema
        schema = {
            "title": "string",
            "authors": ["string"],
            "abstract": "string",
            "key_contributions": ["string"],
            "methods": ["string"],
            "datasets": [{"name": "string", "description": "string", "url": "string"}],
            "experiments": [{"name": "string", "setup": "string", "metrics": ["string"]}],
            "results": ["string"],
            "code_availability": "string or null",
            "keywords": ["string"],
            "limitations": ["string"],
            "future_work": ["string"]
        }

        system_prompt = """You are a research paper analyzer. Extract structured information from academic papers.
Be thorough and precise. Focus on technical details, methods, and reproducibility information."""

        extraction_prompt = f"""Analyze this research paper and extract the following information:

Paper Title: {paper.title}

Abstract:
{paper.abstract}

Full Content Preview:
{content_preview}

Extract and structure the following:
1. Key contributions (main findings/innovations)
2. Methods/Approaches used (algorithms, techniques, frameworks)
3. Datasets (name, description, source URL if mentioned)
4. Experiments (experimental setup, evaluation metrics)
5. Main results (quantitative and qualitative findings)
6. Code availability (GitHub links, etc.)
7. Keywords (main topics/concepts)
8. Limitations (acknowledged by authors)
9. Future work (suggested by authors)

Provide a comprehensive extraction focusing on reproducibility and implementation details."""

        # Get structured response from LLM
        extracted = self.llm.generate_structured(
            extraction_prompt,
            schema=schema,
            system_prompt=system_prompt
        )

        # Merge with paper metadata
        extracted["title"] = paper.title or extracted.get("title", "Unknown")
        extracted["authors"] = paper.authors or extracted.get("authors", [])
        extracted["abstract"] = paper.abstract or extracted.get("abstract", "")

        return extracted

    def _prepare_content(self, paper: Paper, max_chars: int = 15000) -> str:
        """Prepare paper content for LLM processing"""

        # Prioritize sections
        priority_sections = ["methods", "experiments", "results", "approach", "methodology"]
        content_parts = []

        # Add priority sections first
        for section_name in priority_sections:
            if section_name in paper.sections:
                content_parts.append(f"## {section_name.upper()}\n{paper.sections[section_name]}")

        # Add remaining sections
        for section_name, section_content in paper.sections.items():
            if section_name not in priority_sections and section_name != "references":
                content_parts.append(f"## {section_name.upper()}\n{section_content}")

        # Join and truncate if needed
        content = "\n\n".join(content_parts)
        if len(content) > max_chars:
            content = content[:max_chars] + "\n\n... [truncated]"

        return content

    def extract_implementation_details(self, summary: PaperSummary) -> Dict[str, Any]:
        """Extract specific details needed for implementation"""

        prompt = f"""Based on this paper summary, extract specific implementation details:

Methods: {summary.methods}
Experiments: {summary.experiments}
Datasets: {summary.datasets}

Provide:
1. Algorithm/model architectures (with hyperparameters if mentioned)
2. Training procedures (optimizer, learning rate, batch size, epochs, etc.)
3. Data preprocessing steps
4. Evaluation metrics and procedures
5. Hardware/software requirements mentioned

Focus on details needed to reproduce the experiments."""

        schema = {
            "architectures": [{"name": "string", "details": "string", "hyperparameters": {}}],
            "training": {"optimizer": "string", "learning_rate": "number", "batch_size": "number", "epochs": "number", "other": {}},
            "preprocessing": ["string"],
            "evaluation": {"metrics": ["string"], "procedure": "string"},
            "requirements": {"hardware": ["string"], "software": ["string"]}
        }

        details = self.llm.generate_structured(prompt, schema=schema)
        return details

    def generate_research_questions(self, summary: PaperSummary) -> List[str]:
        """Generate potential research questions based on paper"""

        prompt = f"""Based on this paper summary, generate research questions for follow-up work:

Title: {summary.title}
Key Contributions: {summary.key_contributions}
Limitations: {summary.limitations}
Future Work: {summary.future_work}

Generate 5-10 specific, actionable research questions that could extend or improve upon this work.
Focus on:
- Addressing stated limitations
- Exploring suggested future work
- Applying methods to new domains
- Improving upon the proposed approach"""

        response = self.llm.generate(prompt)

        # Parse research questions
        questions = []
        for line in response.split('\n'):
            line = line.strip()
            # Look for numbered or bulleted lists
            if re.match(r'^[\d\-\*]+\.?\s+', line):
                question = re.sub(r'^[\d\-\*]+\.?\s+', '', line)
                if question:
                    questions.append(question)

        return questions
