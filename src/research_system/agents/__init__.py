"""Research system agents"""

from .literature_survey import LiteratureSurveyAgent
from .gap_analysis import GapAnalysisAgent
from .proposal_generator import ProposalAgent
from .experiment_designer import ExperimentDesignAgent
from .implementation import ImplementationAgent
from .execution import ExecutionAgent
from .analysis import AnalysisAgent
from .paper_writer import PaperWriterAgent
from .reviewer import ReviewAgent

__all__ = [
    "LiteratureSurveyAgent",
    "GapAnalysisAgent",
    "ProposalAgent",
    "ExperimentDesignAgent",
    "ImplementationAgent",
    "ExecutionAgent",
    "AnalysisAgent",
    "PaperWriterAgent",
    "ReviewAgent"
]
