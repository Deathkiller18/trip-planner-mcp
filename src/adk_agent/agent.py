import os, json
from dotenv import load_dotenv
from google.adk.agents import Agent, SubAgent
from google.adk.models import Gemini
from google.adk.tools.mcp import MCPToolset

load_dotenv()

MODEL = os.getenv("MODEL_NAME", "gemini-2.5-flash")

# Configure model (Vertex AI)
model = Gemini(model_name=MODEL)

# Connect to the MCP server.
# Option A: stdio (local process). Provide an executable command list.
mcp_toolset = MCPToolset(
    label="trip-mcp",
    transport="stdio",
    command=["python", "-m", "src.mcp_server"],
)

# Option B: HTTP/SSE (Cloud Run). Set MCP_SERVER_URL env and uncomment:
# mcp_url = os.getenv("MCP_SERVER_URL")  # e.g., https://trip-mcp-<hash>-uc.a.run.app
# if mcp_url:
#     mcp_toolset = MCPToolset(label="trip-mcp", transport="sse", url=mcp_url)

# Define a specialist sub‑agent that plans trips and uses the MCP tools
planner = SubAgent(
    name="PlannerAgent",
    instructions=(
        "You are a multilingual travel planner. "
        "Use the MCP tools to fetch weather, hotels, transport and events. "
        "Always produce a day‑by‑day plan with times, and respect budget/transport."
    ),
    model=model,
    tools=[mcp_toolset],
)

# Root agent that routes user prompts and asks PlannerAgent for help
root = Agent(
    name="RootAgent",
    model=model,
    instructions=(
        "You are the entrypoint. If the user asks about trips, delegate to PlannerAgent. "
        "Combine PlannerAgent results into a concise, well‑structured response."
    ),
    tools=[],
    subagents=[planner],
)

if __name__ == "__main__":
    # Launch the ADK Dev UI (CLI/HTTP depending on adk version)
    # In newer ADK, Agent.run() starts a local app at http://127.0.0.1:8080
    root.run()
