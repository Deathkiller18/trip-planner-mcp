import os, json, asyncio
from dotenv import load_dotenv
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from .tools import travel_tools as t

load_dotenv()

server = Server("trip-planner-mcp")

# Register tool schemas
server.add_tool(
    Tool(
        name="get_weather",
        description="Get tmax/tmin/precip-prob for a city/date (YYYY-MM-DD).",
        inputSchema={
            "type": "object",
            "properties": {
                "location": {"type": "string"},
                "trip_date": {"type": "string"},
            },
            "required": ["location", "trip_date"],
        },
    )
)
server.add_tool(
    Tool(
        name="search_hotels",
        description="Search hotels within budget and compute totals.",
        inputSchema={
            "type": "object",
            "properties": {
                "area": {"type": "string"},
                "budget_per_night": {"type": "integer"},
                "rooms": {"type": "integer"},
                "nights": {"type": "integer"},
            },
            "required": ["area"],
        },
    )
)
server.add_tool(
    Tool(
        name="transport_options",
        description="List flight/train/bus options between cities on date.",
        inputSchema={
            "type": "object",
            "properties": {
                "source": {"type": "string"},
                "dest": {"type": "string"},
                "date_str": {"type": "string"},
            },
            "required": ["source", "dest", "date_str"],
        },
    )
)
server.add_tool(
    Tool(
        name="get_popular_places",
        description="Return demo popular places (replace with Places API).",
        inputSchema={
            "type": "object",
            "properties": {
                "location": {"type": "string"},
                "max_results": {"type": "integer"},
            },
            "required": ["location"],
        },
    )
)
server.add_tool(
    Tool(
        name="get_events_info",
        description="Return demo events between start and end dates.",
        inputSchema={
            "type": "object",
            "properties": {
                "location": {"type": "string"},
                "start": {"type": "string"},
                "end": {"type": "string"},
                "max_results": {"type": "integer"},
            },
            "required": ["location", "start", "end"],
        },
    )
)
server.add_tool(
    Tool(
        name="optimize_itinerary",
        description="Greedy itinerary optimizer: sort by priority, add buffers.",
        inputSchema={
            "type": "object",
            "properties": {
                "day_plan": {"type": "array", "items": {"type": "object"}},
            },
            "required": ["day_plan"],
        },
    )
)
server.add_tool(
    Tool(
        name="social_media_suggestions",
        description="Suggest photo spots and hashtags for a location.",
        inputSchema={
            "type": "object",
            "properties": {"location": {"type": "string"}},
            "required": ["location"],
        },
    )
)
server.add_tool(
    Tool(
        name="save_trip_plan",
        description="Serialize a plan to JSON/HTML/PDF and return paths.",
        inputSchema={
            "type": "object",
            "properties": {"plan": {"anyOf": [{"type":"object"},{"type":"array"},{"type":"string"}]}},
            "required": ["plan"],
        },
    )
)

# Tool dispatch
@server.call_tool("get_weather")
async def _(params: dict):
    res = t.get_weather(params["location"], params["trip_date"])
    return [TextContent(type="text", text=json.dumps(res))]

@server.call_tool("search_hotels")
async def _(params: dict):
    res = t.search_hotels(
        params["area"],
        params.get("budget_per_night", 5000),
        params.get("rooms", 1),
        params.get("nights", 3),
    )
    return [TextContent(type="text", text=json.dumps(res))]

@server.call_tool("transport_options")
async def _(params: dict):
    res = t.transport_options(params["source"], params["dest"], params["date_str"])
    return [TextContent(type="text", text=json.dumps(res))]

@server.call_tool("get_popular_places")
async def _(params: dict):
    res = t.get_popular_places(params["location"], params.get("max_results", 10))
    return [TextContent(type="text", text=json.dumps(res))]

@server.call_tool("get_events_info")
async def _(params: dict):
    res = t.get_events_info(params["location"], params["start"], params["end"], params.get("max_results", 10))
    return [TextContent(type="text", text=json.dumps(res))]

@server.call_tool("optimize_itinerary")
async def _(params: dict):
    res = t.optimize_itinerary(params["day_plan"])
    return [TextContent(type="text", text=json.dumps(res))]

@server.call_tool("social_media_suggestions")
async def _(params: dict):
    res = t.social_media_suggestions(params["location"])
    return [TextContent(type="text", text=json.dumps(res))]

@server.call_tool("save_trip_plan")
async def _(params: dict):
    res = t.save_trip_plan(params["plan"])
    return [TextContent(type="text", text=json.dumps(res))]

# ---- stdio entry ----
async def main_stdio():
    async with stdio_server() as (read, write):
        await server.run(read, write)

# ---- HTTP/SSE bridge (optional) ----
# A minimal health endpoint to confirm the container is up.
http_app = FastAPI()

@http_app.get("/healthz")
async def healthz():
    return JSONResponse({"status":"ok","server":"trip-planner-mcp"})

if __name__ == "__main__":
    asyncio.run(main_stdio())
