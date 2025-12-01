# Agent Engine / LangGraph

This repository ships a ready entrypoint for LangGraph Agent Engine consumers. The graph is compiled in `langgraph_entry.py` and referenced by `langgraph.json`.

## Running with LangGraph CLI
1) Install the CLI: `pip install -U langgraph-cli`
2) Ensure `.env` contains `TAVILY_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY` (and `MONGODB_URI` if you want persistence).
3) From the repo root, run `langgraph dev` (reads `langgraph.json`) to serve the `agent` graph defined in that file.

The CLI will load `langgraph_entry.py:graph`, so any future changes to the workflow should keep that module path stable or update `langgraph.json` accordingly.

## Programmatic invocation
If you want to call the compiled graph directly (outside FastAPI), import it and invoke with the same input contract used by the API:

```python
import asyncio
from langgraph_entry import graph

result = asyncio.run(
    graph.ainvoke(
        {
            "company": "ExampleCo",
            "industry": "software",
            "hq_location": "SF",
            "job_id": "demo-job",  # include to collect metrics/pause-resume events
        }
    )
)
print(result["report"])
```

Notes:
- The FastAPI wrapper handles SSE streaming, PDF generation, and session snapshots. If you bypass it, create your own `job_status[job_id]` entry if you need progress/metric events.
- `langgraph.json` can also be used with other Agent Engine runners that consume compiled LangGraph definitions; just point them to `./langgraph_entry.py:graph`.
