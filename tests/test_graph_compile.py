import os

from backend.graph import Graph
from backend.services.session import SessionService


def test_graph_compiles(monkeypatch):
    # Ensure required API keys exist for constructors (no network calls expected)
    monkeypatch.setenv("TAVILY_API_KEY", "dummy")
    monkeypatch.setenv("OPENAI_API_KEY", "dummy")
    monkeypatch.setenv("GEMINI_API_KEY", "dummy")

    graph = Graph(company="TestCo", url=None, hq_location=None, industry=None, job_id="test_job", session_service=SessionService())
    compiled = graph.compile()

    assert compiled is not None
