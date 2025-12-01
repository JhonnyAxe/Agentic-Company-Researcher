# Evaluation

Light checks to keep the workflow healthy without requiring live API calls.

## Offline smoke tests
- `pytest tests/test_graph_compile.py` (compilation only; sets dummy env keys).
- `pytest tests/test_control.py tests/test_session_service.py` (pause/resume + session snapshot compaction).
- `pytest tests` to run everything locally; no network calls expected.

## Optional live smoke
To run a live end-to-end request (requires real keys and will hit APIs):
1) Export `TAVILY_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`.
2) `uvicorn application:app --reload`
3) `curl -X POST http://localhost:8000/research -H "Content-Type: application/json" -d '{"company":"ExampleCo","industry":"software","hq_location":"SF"}'`
4) Stream progress: `curl http://localhost:8000/research/<job_id>/stream`

Note: Pause/resume available at `/research/<job_id>/pause` and `/resume`.
