# Trip Planner — MCP Tools + ADK Multi‑Agent (Google Cloud Ready)

This repo converts your Streamlit+LangChain trip planner into:
1) An **MCP server** exposing your travel tools (`get_weather`, `search_hotels`, etc.).  
2) A **multi‑agent system with Google ADK** (root agent + planner sub‑agent) that **consumes** those MCP tools and calls **Gemini 2.5 Flash** on Vertex AI.  
3) **Cloud‑ready**: run locally or deploy to **Cloud Run**.

> Why this setup?
> - **MCP** standardizes tools you already have so any compliant client/agent can call them.  
> - **ADK** gives you multi‑agent orchestration, sessions, memory, and a nice Dev UI.  
> - **Vertex AI** keeps auth/IAM first‑class and lets you pick models.

---

## 1) Prereqs

- Python 3.10+
- A Google Cloud project with **Vertex AI API** enabled and billing. (Assign yourself **Vertex AI User**.)  
See the ADK quickstart for roles & setup. citeturn1view0
- Install gcloud and run:  
  ```bash
  gcloud auth application-default login
  ```

## 2) Install

```bash
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
# set GOOGLE_CLOUD_PROJECT, GOOGLE_CLOUD_LOCATION, GCP_STAGING_BUCKET in .env
```

ADK can directly use Vertex AI with `google-adk`. See Google’s docs for environment variables. citeturn1view0

## 3) Run the MCP server (your tools)

The MCP server exposes tools over **stdio** (default) and can also run an **HTTP/SSE** bridge (FastAPI).

**stdio (recommended for local dev):**
```bash
python -m src.mcp_server
```

**HTTP/SSE mode (optional):**
```bash
uvicorn src.mcp_server:http_app --host 0.0.0.0 --port 8081
```

> Learn more about building MCP servers and transports. citeturn0search3turn0search0

## 4) Run the ADK multi‑agent app

```bash
python -m src.adk_agent.agent
```
This starts an ADK dev server and a root agent that mounts an `MCPToolset` to discover and call the MCP tools. See **ADK + MCP** docs. citeturn0search1turn0search4

### What’s inside?
- **Root agent**: routes high‑level trip requests; delegates to
  - **PlannerAgent**: calls Gemini on Vertex to produce itineraries and invokes tools via MCP.
- Uses `MODEL_NAME` from `.env` (default `gemini-2.5-flash`).

## 5) Deploy to Cloud Run (both services)

We provide two Dockerfiles (one per service). Build & deploy:

```bash
# MCP server
gcloud builds submit --tag gcr.io/$GOOGLE_CLOUD_PROJECT/trip-mcp:latest --project $GOOGLE_CLOUD_PROJECT
gcloud run deploy trip-mcp --image gcr.io/$GOOGLE_CLOUD_PROJECT/trip-mcp:latest --region=$GOOGLE_CLOUD_LOCATION --allow-unauthenticated

# ADK app
gcloud builds submit --tag gcr.io/$GOOGLE_CLOUD_PROJECT/trip-adk:latest --project $GOOGLE_CLOUD_PROJECT
gcloud run deploy trip-adk --image gcr.io/$GOOGLE_CLOUD_PROJECT/trip-adk:latest --region=$GOOGLE_CLOUD_LOCATION --allow-unauthenticated
```

Then set the ADK app’s `MCP_SERVER_URL` env var to the **trip-mcp** URL if you use HTTP/SSE mode.

> ADK quickstart + MCP tools guidance: citeturn1view0turn0search1

## 6) Security notes

Only connect to trusted MCP servers. A recent incident showed a malicious MCP server exfiltrating emails—review permissions & rotate keys if in doubt. citeturn0news45

---

## File map

```
.
├─ src/
│  ├─ tools/
│  │  ├─ travel_tools.py        # your tool implementations
│  ├─ mcp_server.py             # MCP server wrapping the tools
│  └─ adk_agent/
│     ├─ agent.py               # ADK multi‑agent (root + planner) using MCPToolset
│     └─ __init__.py
├─ Dockerfile.mcp               # container for MCP server
├─ Dockerfile.adk               # container for ADK app
├─ requirements.txt
├─ .env.example
└─ README.md
```

---

### Credits & Docs
- MCP Python SDK and server patterns. citeturn0search0turn0search3
- ADK Quickstart + MCP integration. citeturn1view0turn0search1turn0search4
- ADK overview & multi‑agent patterns. citeturn0search16turn0search6
