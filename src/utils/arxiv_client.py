"""ArXiv API client for fetching papers"""

import os
import re
from typing import Optional, Dict, Any
from pathlib import Path


class ArxivClient:
    """Client for interacting with ArXiv API"""

    def __init__(self, download_dir: str = "papers"):
        self.download_dir = Path(download_dir)
        self.download_dir.mkdir(exist_ok=True)

    def extract_arxiv_id(self, url: str) -> Optional[str]:
        """Extract ArXiv ID from URL or string"""
        patterns = [
            r'arxiv\.org/abs/(\d+\.\d+)',
            r'arxiv\.org/pdf/(\d+\.\d+)',
            r'^(\d+\.\d+)$'
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None

    def fetch_paper(self, arxiv_id: str) -> Dict[str, Any]:
        """Fetch paper metadata and PDF from ArXiv"""
        try:
            import arxiv
        except ImportError:
            raise ImportError("arxiv package not installed. Run: pip install arxiv")

        # Search for paper
        search = arxiv.Search(id_list=[arxiv_id])
        paper = next(search.results())

        # Download PDF
        pdf_path = self.download_dir / f"{arxiv_id.replace('/', '_')}.pdf"
        paper.download_pdf(filename=str(pdf_path))

        # Extract metadata
        metadata = {
            "arxiv_id": arxiv_id,
            "title": paper.title,
            "authors": [author.name for author in paper.authors],
            "abstract": paper.summary,
            "published": paper.published.isoformat() if paper.published else None,
            "updated": paper.updated.isoformat() if paper.updated else None,
            "categories": paper.categories,
            "primary_category": paper.primary_category,
            "pdf_path": str(pdf_path),
            "pdf_url": paper.pdf_url,
            "arxiv_url": paper.entry_id
        }

        return metadata

    def fetch_from_url(self, url: str) -> Optional[Dict[str, Any]]:
        """Fetch paper from ArXiv URL"""
        arxiv_id = self.extract_arxiv_id(url)
        if not arxiv_id:
            return None
        return self.fetch_paper(arxiv_id)

    def search_papers(
        self,
        query: str,
        max_results: int = 10,
        sort_by: str = "relevance"
    ) -> list[Dict[str, Any]]:
        """Search for papers on ArXiv"""
        try:
            import arxiv
        except ImportError:
            raise ImportError("arxiv package not installed. Run: pip install arxiv")

        # Map sort options
        sort_map = {
            "relevance": arxiv.SortCriterion.Relevance,
            "lastUpdatedDate": arxiv.SortCriterion.LastUpdatedDate,
            "submittedDate": arxiv.SortCriterion.SubmittedDate
        }

        search = arxiv.Search(
            query=query,
            max_results=max_results,
            sort_by=sort_map.get(sort_by, arxiv.SortCriterion.Relevance)
        )

        results = []
        for paper in search.results():
            results.append({
                "arxiv_id": paper.get_short_id(),
                "title": paper.title,
                "authors": [author.name for author in paper.authors],
                "abstract": paper.summary,
                "published": paper.published.isoformat() if paper.published else None,
                "categories": paper.categories,
                "pdf_url": paper.pdf_url,
                "arxiv_url": paper.entry_id
            })

        return results
