import logging
from typing import Any, AsyncIterator, Dict

from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph

from .classes.state import InputState, ResearchState
from .services.session import SessionService
from .utils.observability import instrument_async_node
from .nodes import GroundingNode
from .nodes.briefing import Briefing
from .nodes.collector import Collector
from .nodes.curator import Curator
from .nodes.editor import Editor
from .nodes.enricher import Enricher
from .nodes.researchers import (
    CompanyAnalyzer,
    FinancialAnalyst,
    IndustryAnalyzer,
    NewsScanner,
)

logger = logging.getLogger(__name__)

class Graph:
    def __init__(self, company=None, url=None, hq_location=None, industry=None, job_id=None, session_service: SessionService | None = None):
        # Initialize InputState
        self.input_state = InputState(
            company=company,
            company_url=url,
            hq_location=hq_location,
            industry=industry,
            job_id=job_id,
            messages=[
                SystemMessage(content="Expert researcher starting investigation")
            ]
        )
        self.job_id = job_id
        self.session_service = session_service or SessionService()

        # Initialize nodes
        self._init_nodes()
        self._build_workflow()

    def _init_nodes(self):
        """Initialize all workflow nodes"""
        self.ground = GroundingNode()
        self.financial_analyst = FinancialAnalyst()
        self.news_scanner = NewsScanner()
        self.industry_analyst = IndustryAnalyzer()
        self.company_analyst = CompanyAnalyzer()
        self.collector = Collector()
        self.curator = Curator()
        self.enricher = Enricher()
        self.briefing = Briefing()
        self.editor = Editor()

    def _build_workflow(self):
        """Configure the state graph workflow"""
        # Use full ResearchState so downstream nodes can persist richer fields
        self.workflow = StateGraph(ResearchState, input_schema=InputState)
        
        # Add nodes with their respective processing functions
        self.workflow.add_node("grounding", instrument_async_node(self.ground.run, "grounding"))
        self.workflow.add_node("financial_analyst", instrument_async_node(self.financial_analyst.run, "financial_analyst"))
        self.workflow.add_node("news_scanner", instrument_async_node(self.news_scanner.run, "news_scanner"))
        self.workflow.add_node("industry_analyst", instrument_async_node(self.industry_analyst.run, "industry_analyst"))
        self.workflow.add_node("company_analyst", instrument_async_node(self.company_analyst.run, "company_analyst"))
        self.workflow.add_node("collector", instrument_async_node(self.collector.run, "collector"))
        self.workflow.add_node("curator", instrument_async_node(self.curator.run, "curator"))
        self.workflow.add_node("enricher", instrument_async_node(self.enricher.run, "enricher"))
        self.workflow.add_node("briefing", instrument_async_node(self.briefing.run, "briefing"))
        self.workflow.add_node("editor", instrument_async_node(self.editor.run, "editor"))

        # Configure workflow edges
        self.workflow.set_entry_point("grounding")
        self.workflow.set_finish_point("editor")
        
        research_nodes = [
            "financial_analyst", 
            "news_scanner",
            "industry_analyst", 
            "company_analyst"
        ]

        # Connect grounding to all research nodes
        for node in research_nodes:
            self.workflow.add_edge("grounding", node)
            self.workflow.add_edge(node, "collector")

        # Connect remaining nodes
        self.workflow.add_edge("collector", "curator")
        self.workflow.add_edge("curator", "enricher")
        self.workflow.add_edge("enricher", "briefing")
        self.workflow.add_edge("briefing", "editor")

    async def run(self, thread: Dict[str, Any]) -> AsyncIterator[Dict[str, Any]]:
        """Execute the research workflow"""
        compiled_graph = self.workflow.compile()
        # If we have a saved snapshot, seed the thread for potential resume/debug
        if self.job_id:
            saved_state = self.session_service.load_state(self.job_id)
            if saved_state:
                thread = {**thread, "last_state": saved_state}

        async for state in compiled_graph.astream(
            self.input_state,
            thread
        ):
            if self.job_id:
                try:
                    self.session_service.save_state(self.job_id, state)
                except Exception as exc:
                    logger.warning("Failed to save session state for %s: %s", self.job_id, exc)
            yield state
    
    def compile(self):
        graph = self.workflow.compile()
        return graph
