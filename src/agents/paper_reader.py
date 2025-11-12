"""Paper reading and parsing module"""

import re
from pathlib import Path
from typing import Dict, Any, Optional, List
from dataclasses import dataclass


@dataclass
class Paper:
    """Paper data structure"""
    title: str
    authors: List[str]
    abstract: str
    content: str
    metadata: Dict[str, Any]
    source_path: str
    sections: Dict[str, str]


class PaperReader:
    """Read and parse academic papers from various sources"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.download_dir = Path(config.get("download_dir", "papers"))
        self.download_dir.mkdir(exist_ok=True)
        self.max_pages = config.get("max_pages", 50)

    def read_paper(
        self,
        source: str,
        source_type: str = "auto"
    ) -> Paper:
        """Read paper from various sources"""

        if source_type == "auto":
            source_type = self._detect_source_type(source)

        if source_type == "arxiv":
            return self._read_arxiv(source)
        elif source_type == "pdf":
            return self._read_pdf(source)
        elif source_type == "url":
            return self._read_url(source)
        else:
            raise ValueError(f"Unsupported source type: {source_type}")

    def _detect_source_type(self, source: str) -> str:
        """Detect source type from input"""
        if "arxiv.org" in source:
            return "arxiv"
        elif source.endswith(".pdf"):
            return "pdf"
        elif source.startswith("http"):
            return "url"
        else:
            raise ValueError(f"Cannot detect source type for: {source}")

    def _read_arxiv(self, arxiv_url: str) -> Paper:
        """Read paper from ArXiv"""
        from ..utils.arxiv_client import ArxivClient

        client = ArxivClient(str(self.download_dir))
        metadata = client.fetch_from_url(arxiv_url)

        if not metadata:
            raise ValueError(f"Could not fetch paper from: {arxiv_url}")

        # Extract text from PDF
        content, sections = self._extract_pdf_content(metadata["pdf_path"])

        return Paper(
            title=metadata["title"],
            authors=metadata["authors"],
            abstract=metadata["abstract"],
            content=content,
            metadata=metadata,
            source_path=metadata["pdf_path"],
            sections=sections
        )

    def _read_pdf(self, pdf_path: str) -> Paper:
        """Read paper from local PDF"""
        path = Path(pdf_path)
        if not path.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")

        content, sections = self._extract_pdf_content(str(path))

        # Try to extract metadata from content
        metadata = self._extract_metadata_from_text(content)

        return Paper(
            title=metadata.get("title", path.stem),
            authors=metadata.get("authors", []),
            abstract=metadata.get("abstract", ""),
            content=content,
            metadata=metadata,
            source_path=str(path),
            sections=sections
        )

    def _read_url(self, url: str) -> Paper:
        """Read paper from URL (download PDF first)"""
        import requests

        # Download PDF
        response = requests.get(url)
        response.raise_for_status()

        # Save temporarily
        filename = url.split("/")[-1]
        if not filename.endswith(".pdf"):
            filename = "paper.pdf"

        pdf_path = self.download_dir / filename
        pdf_path.write_bytes(response.content)

        return self._read_pdf(str(pdf_path))

    def _extract_pdf_content(self, pdf_path: str) -> tuple[str, Dict[str, str]]:
        """Extract text content and sections from PDF"""
        try:
            import pdfplumber
        except ImportError:
            raise ImportError("pdfplumber not installed. Run: pip install pdfplumber")

        full_text = []
        sections = {}
        current_section = None
        section_text = []

        # Section headers to look for
        section_patterns = [
            r'^abstract',
            r'^introduction',
            r'^related work',
            r'^methodology',
            r'^methods',
            r'^approach',
            r'^experiments?',
            r'^results?',
            r'^evaluation',
            r'^discussion',
            r'^conclusion',
            r'^references',
            r'^appendix'
        ]

        with pdfplumber.open(pdf_path) as pdf:
            # Check page count
            if len(pdf.pages) > self.max_pages:
                print(f"Warning: PDF has {len(pdf.pages)} pages, limiting to {self.max_pages}")

            for i, page in enumerate(pdf.pages[:self.max_pages]):
                text = page.extract_text()
                if not text:
                    continue

                full_text.append(text)

                # Try to identify sections
                lines = text.split('\n')
                for line in lines:
                    line_lower = line.strip().lower()

                    # Check if this is a section header
                    is_header = False
                    for pattern in section_patterns:
                        if re.match(pattern, line_lower):
                            # Save previous section
                            if current_section and section_text:
                                sections[current_section] = '\n'.join(section_text)

                            # Start new section
                            current_section = line_lower.split()[0]
                            section_text = []
                            is_header = True
                            break

                    if not is_header and current_section:
                        section_text.append(line)

        # Save last section
        if current_section and section_text:
            sections[current_section] = '\n'.join(section_text)

        return '\n'.join(full_text), sections

    def _extract_metadata_from_text(self, text: str) -> Dict[str, Any]:
        """Extract metadata from paper text"""
        metadata = {}

        # Try to find title (usually first few lines, all caps or bold)
        lines = text.split('\n')[:20]
        for i, line in enumerate(lines):
            line = line.strip()
            if len(line) > 10 and len(line) < 200:
                metadata["title"] = line
                break

        # Try to find abstract
        abstract_match = re.search(
            r'abstract[:\s]+(.+?)(?:introduction|\n\n|\d+\s+introduction)',
            text,
            re.IGNORECASE | re.DOTALL
        )
        if abstract_match:
            metadata["abstract"] = abstract_match.group(1).strip()

        # Try to find authors (usually after title)
        # This is challenging without proper parsing, so we'll leave it empty
        metadata["authors"] = []

        return metadata
