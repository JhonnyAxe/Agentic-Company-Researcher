# Agentic Company Researcher 🔍

![web ui](<static/ui-1.png>)

A multi-agent tool that generates comprehensive company research reports. The platform uses a pipeline of AI agents to gather, curate, and synthesize information about any company.

## Problem / Solution / Value (Enterprise track)
- Problem: Analysts waste time stitching together company info across web, filings, and news; context is lost between requests.
- Solution: LangGraph pipeline with parallel research nodes (company/industry/financial/news), curation, enrichment, Gemini briefings, and GPT editor that streams a clean markdown report.
- Value: Cuts manual research time, keeps a consistent structure, and supports pause/resume plus memory snapshots for long runs.

## Features

- **Multi-Source Research**: Gathers data from various sources, including company websites, news articles, financial reports, and industry analyses
- **AI-Powered Content Filtering**: Uses Tavily's relevance scoring for content curation
- **Asynchronous Processing**: Efficient polling-based architecture for tracking research progress
- **Dual Model Architecture**:
  - Gemini 2.5 Flash for high-context research synthesis (briefings)
  - GPT-5.1 for researchers (query generation/analysis) and GPT-4o for precise report editing/formatting
- **Modern React Frontend**: Responsive UI with progress tracking and download options
- **Modular Architecture**: Built using a pipeline of specialized research and processing nodes
- **Sessions & Memory**: In-memory snapshots per `job_id` (optional Mongo persistence) for resume/debug
- **Observability & Control**: Per-node timing metrics, SSE event stream, pause/resume endpoints

## Agent Framework

### Research Pipeline

The platform follows an agentic framework with specialized nodes that process data sequentially:

1. **Research Nodes**:
   - `CompanyAnalyzer`: Researches core business information
   - `IndustryAnalyzer`: Analyzes market position and trends
   - `FinancialAnalyst`: Gathers financial metrics and performance data
   - `NewsScanner`: Collects recent news and developments

2. **Processing Nodes**:
   - `Collector`: Aggregates research data from all analyzers
   - `Curator`: Implements content filtering and relevance scoring
   - `Briefing`: Generates category-specific summaries using Gemini 2.5 Flash
   - `Editor`: Compiles and formats the briefings into a final report using GPT-5.1
   - `Session hooks`: Session snapshots saved after each node; pause/resume respected before node execution

   ![web ui](<static/agent-flow.png>)

### Content Generation Architecture

The platform leverages separate models for optimal performance:

1. **Gemini 2.5 Flash** (`briefing.py`):
   - Handles high-context research synthesis tasks
   - Excels at processing and summarizing large volumes of data
   - Used for generating initial category briefings
   - Efficient at maintaining context across multiple documents

2. **GPT-5.1** (`editor.py`):
   - Specializes in precise formatting and editing tasks
   - Handles markdown structure and consistency
   - Superior at following exact formatting instructions
   - Used for:
     - Final report compilation
     - Content deduplication
     - Markdown formatting
     - Real-time report streaming

This approach combines Gemini's strength in handling large context windows with GPT-5.1's precision in following specific formatting instructions.

### Content Curation System

The platform uses a content filtering system in `curator.py`:

1. **Relevance Scoring**:
   - Documents are scored by Tavily's AI-powered search
   - A minimum threshold (default 0.4) is required to proceed
   - Scores reflect relevance to the specific research query
   - Higher scores indicate better matches to the research intent

2. **Document Processing**:
   - Content is normalized and cleaned
   - URLs are deduplicated and standardized
   - Documents are sorted by relevance scores
   - Research runs asynchronously in the background

### Backend Architecture

The platform delivers progress primarily via Server-Sent Events (SSE) while keeping a simple pollable fallback:

![web ui](<static/ui-2.png>)

1. **Backend Implementation**:
   - FastAPI with async background jobs
   - Job status stored in memory (optional Mongo), with SSE-friendly event queue
   - Research tasks run in the background
   
2. **Frontend Integration**:
   - React frontend submits research requests
   - Receives `job_id` for tracking
   - Streams `/research/{job_id}/stream` for live progress/metrics/pause markers
   - Can optionally poll `/research/{job_id}/report` (especially when Mongo persistence is enabled)

3. **API Endpoints**:
   - `POST /research`: Submit new research request
   - `GET /research/{job_id}/stream`: SSE stream with progress, metric events, pause/resume markers
   - `GET /research/{job_id}/report`: Poll for completed report (fallback/Mongo-backed)
   - `POST /generate-pdf`: Generate PDF from report content
   - `POST /research/{job_id}/pause` and `/resume`: Control long-running jobs (respected at each node boundary)

## Setup

### Quick Setup (Recommended)

The easiest way to get started is using the setup script, which automatically detects and uses `uv` for faster Python package installation when available:

1. Clone the repository:
```bash
git clone https://github.com/JhonnyAxe/Agentic-Company-Researcher
cd company-research-agent
```

2. Make the setup script executable and run it:
```bash
chmod +x setup.sh
./setup.sh
```

The setup script will:

- Detect and use `uv` for faster Python package installation (if available)
- Check for required Python and Node.js versions
- Optionally create a Python virtual environment (recommended)
- Install all dependencies (Python and Node.js)
- Guide you through setting up your environment variables
- Optionally start both backend and frontend servers

> **💡 Pro Tip**: Install [uv](https://github.com/astral-sh/uv) for significantly faster Python package installation:
>
> ```bash
> curl -LsSf https://astral.sh/uv/install.sh | sh
> ```

You'll need the following API keys ready:
- Tavily API Key
- Google Gemini API Key
- OpenAI API Key
- Google Maps API Key
- MongoDB URI (optional)

### Manual Setup

If you prefer to set up manually, follow these steps:

1. Clone the repository:
```bash
git clone https://github.com/JhonnyAxe/Agentic-Company-Researcher
cd company-research-agent
```

2. Install backend dependencies:
```bash
# Optional: Create and activate virtual environment
# With uv (faster - recommended if available):
uv venv .venv
source .venv/bin/activate

# Or with standard Python:
# python -m venv .venv
# source .venv/bin/activate

# Install Python dependencies
# With uv (faster):
uv pip install -r requirements.txt

# Or with pip:
# pip install -r requirements.txt
```

3. Install frontend dependencies:
```bash
cd ui
npm install
```

4. **Set up Environment Variables**:

This project requires two separate `.env` files for the backend and frontend.

**For the Backend:**

Create a `.env` file in the project's root directory and add your backend API keys:

```env
TAVILY_API_KEY=your_tavily_key
GEMINI_API_KEY=your_gemini_key
OPENAI_API_KEY=your_openai_key

# Optional: Enable MongoDB persistence
# MONGODB_URI=your_mongodb_connection_string
```

**For the Frontend:**

Create a `.env` file inside the `ui` directory. You can copy the example file first:

```bash
cp ui/.env.development.example ui/.env
```

Then, open `ui/.env` and add your frontend environment variables:

```env
VITE_API_URL=http://localhost:8000
VITE_GOOGLE_MAPS_API_KEY=your_google_maps_api_key_here
```

### Docker Setup

The application can be run using Docker and Docker Compose:

1. Clone the repository:
```bash
git clone https://github.com/JhonnyAxe/Agentic-Company-Researcher
cd company-research-agent
```

2. **Set up Environment Variables**:

The Docker setup uses two separate `.env` files.

**For the Backend:**

Create a `.env` file in the project's root directory with your backend API keys:

```env
TAVILY_API_KEY=your_tavily_key
GEMINI_API_KEY=your_gemini_key
OPENAI_API_KEY=your_openai_key

# Optional: Enable MongoDB persistence
# MONGODB_URI=your_mongodb_connection_string
```

**For the Frontend:**

Create a `.env` file inside the `ui` directory. You can copy the example file first:

```bash
cp ui/.env.development.example ui/.env
```

Then, open `ui/.env` and add your frontend environment variables:

```env
VITE_API_URL=http://localhost:8000
VITE_GOOGLE_MAPS_API_KEY=your_google_maps_api_key_here
```

3. Build and start the containers:
```bash
docker compose up --build
```

This will start both the backend and frontend services:
- Backend API will be available at `http://localhost:8000`
- Frontend will be available at `http://localhost:5174`

To stop the services:
```bash
docker compose down
```

Note: When updating environment variables in `.env`, you'll need to restart the containers:
```bash
docker compose down && docker compose up
```

### Running the Application

1. Start the backend server (choose one):
```bash
# Option 1: Direct Python Module
python -m application.py

# Option 2: FastAPI with Uvicorn
uvicorn application:app --reload --port 8000
```

2. In a new terminal, start the frontend:
```bash
cd ui
npm run dev
```

3. Access the application at `http://localhost:5173`

## Usage

### Local Development

1. Start the backend server (choose one option):

   **Option 1: Direct Python Module**
   ```bash
   python -m application.py
   ```

   **Option 2: FastAPI with Uvicorn**
   ```bash
   # Install uvicorn if not already installed
   # With uv (faster):
   uv pip install uvicorn
   # Or with pip:
   # pip install uvicorn

   # Run the FastAPI application with hot reload
   uvicorn application:app --reload --port 8000
   ```

   The backend will be available at:
   - API Endpoint: `http://localhost:8000`

2. Start the frontend development server:
   ```bash
   cd ui
   npm run dev
   ```

3. Access the application at `http://localhost:5173`

> **⚡ Performance Note**: If you used `uv` during setup, you'll benefit from significantly faster package installation and dependency resolution. `uv` is a modern Python package manager written in Rust that can be 10-100x faster than pip.

### Deployment Options

The application can be deployed to various cloud platforms. Here are some common options:

#### AWS Elastic Beanstalk

1. Install the EB CLI:
   ```bash
   pip install awsebcli
   ```

2. Initialize EB application:
   ```bash
   eb init -p python-3.11 tavily-research
   ```

3. Create and deploy:
   ```bash
   eb create tavily-research-prod
   ```

#### Other Deployment Options

- **Docker**: The application includes a Dockerfile for containerized deployment
- **Heroku**: Deploy directly from GitHub with the Python buildpack
- **Google Cloud Run**: Suitable for containerized deployment with automatic scaling

Choose the platform that best suits your needs. The application is platform-agnostic and can be hosted anywhere that supports Python web applications.

### Runtime controls & observability
- Pause/resume: `POST /research/{job_id}/pause` and `/resume`; nodes block while paused.
- Sessions/memory: state snapshots stored in-memory (and optionally Mongo) per `job_id` for debugging/resume context; see `backend/services/session.py`.
- Metrics: per-node timing events emitted via SSE (`type: "metric"`), plus logs with `job_id` correlation.

### Agent Engine / LangGraph
- `langgraph_entry.py` exposes `graph = Graph().compile()`; `langgraph.json` maps the `agent` graph for Agent Engine runners.
- Local CLI run: `pip install -U langgraph-cli && langgraph dev` (reads `langgraph.json`). Ensure `.env` exports Tavily/OpenAI/Gemini keys.
- Programmatic call: 
```python
import asyncio
from langgraph_entry import graph

asyncio.run(graph.ainvoke({"company": "ExampleCo", "industry": "software", "job_id": "demo"}))
```
- Use the FastAPI `/research` endpoint if you need SSE events/PDFs; direct graph calls skip those helpers. More details: `docs/agent_engine.md`.

### Evaluation
- Offline: `pytest tests` (compile, pause/resume controls, session snapshot compaction; no network calls expected).
- Live smoke (requires real keys): start `uvicorn application:app --reload`, POST to `/research`, stream `/research/{job_id}/stream`.
- More details: `evaluation/README.md`.

### Risks & Limitations
- Dependent on Tavily/OpenAI/Gemini rate limits and latency; long or concurrent runs may slow down or throttle.
- Financial/news figures are approximations from public web sources; treat numbers as directional, not audited.
- LLM outputs can hallucinate; prompts enforce references and curator filters low-score sources, but human review is advised.
- Coverage varies by language/region and site crawlability; private or paywalled data is out of scope.

### Deployment notes (Cloud Run friendly)
- Build container: `docker build -t company-researcher .`
- Run locally: `docker run --env-file .env -p 8000:8000 company-researcher`
- Cloud Run: `gcloud run deploy company-researcher --source . --region=<region> --set-env-vars TAVILY_API_KEY=...,...`

### Kaggle submission checklist (Capstone)
- Track: Enterprise Agents.
- Pitch: problem/solution/value in README/writeup; include architecture diagram (see `static/agent-flow.png`).
- Code links: GitHub repo (this).
- Media: optional <3 min YouTube demo (problem, why agents, architecture, demo, build).
- Deployment evidence: note Agent Engine/Cloud Run story.
- Gemini usage (bonus): already used in `backend/nodes/briefing.py`.
- Writeup template: see `docs/WRITEUP_TEMPLATE.md`; submission checklist: `docs/submission_checklist.md`.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [Tavily](https://tavily.com/) for the research API
- All other open-source libraries and their contributors
