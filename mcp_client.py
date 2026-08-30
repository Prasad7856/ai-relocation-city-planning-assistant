from langchain_mcp_adapters.client import MultiServerMCPClient

from config import TAVILY_API_KEY, OPENWEATHER_API_KEY


# ============================================================
# MCP CLIENT
# ============================================================

client = MultiServerMCPClient(
    {
        "tavily": {
            "transport": "streamable_http",
            "url": (
                "https://mcp.tavily.com/mcp/"
                f"?tavilyApiKey={TAVILY_API_KEY}"
            ),
        },

        "weather": {
            "transport": "stdio",

            "command": (
                r"E:\Rag Projects\AI Relocation & City Planning Assistant"
                r"\langgraph_env4\Scripts\python.exe"
            ),

            "args": [
                r"E:\Rag Projects\AI Relocation & City Planning Assistant"
                r"\weather_mcp_server.py"
            ],

            "env": {
                "OPENWEATHER_API_KEY": OPENWEATHER_API_KEY,
            },
        },
    }
)


# ============================================================
# TOOL CACHE
# ============================================================

_tools_cache = None


async def get_tools():
    """
    Load MCP tools once and reuse them.
    """

    global _tools_cache

    if _tools_cache is None:

        try:

            _tools_cache = await client.get_tools()

            print("\n========== MCP TOOLS ==========")

            for tool in _tools_cache:
                print(f"- {tool.name}")

            print("===============================\n")

        except Exception as e:

            print("\n========== MCP ERROR ==========")
            print(f"Type: {type(e).__name__}")
            print(f"Error: {e}")
            print("===============================\n")

            raise

    return _tools_cache


# ============================================================
# GENERIC TOOL CALLER
# ============================================================

async def call_tool(
    tool_name: str,
    args: dict | None = None,
):
    """
    Execute an MCP tool by name.
    """

    tools = await get_tools()

    tool = next(
        (
            tool
            for tool in tools
            if tool.name == tool_name
        ),
        None,
    )

    if tool is None:

        available_tools = [
            tool.name
            for tool in tools
        ]

        raise ValueError(
            f"Tool '{tool_name}' not found. "
            f"Available tools: {available_tools}"
        )

    return await tool.ainvoke(
        args or {}
    )


# ============================================================
# TAVILY SEARCH
# ============================================================

async def tavily_search(query: str):

    return await call_tool(
        "tavily_search",
        {
            "query": query,
        },
    )


# ============================================================
# CITY SEARCH
# ============================================================

async def search_city(
    city: str,
    country: str = "",
):

    query = (
        f"{city} {country} city relocation guide "
        "cost of living neighborhoods transportation "
        "safety lifestyle"
    )

    return await tavily_search(query)


# ============================================================
# HOUSING SEARCH
# ============================================================

async def search_housing(city: str):

    query = (
        f"{city} housing rental market "
        "average rent neighborhoods apartments "
        "best areas to live"
    )

    return await tavily_search(query)


# ============================================================
# COST OF LIVING SEARCH
# ============================================================

async def search_cost_of_living(city: str):

    query = (
        f"{city} cost of living "
        "rent groceries transportation utilities "
        "monthly expenses"
    )

    return await tavily_search(query)


# ============================================================
# JOB SEARCH
# ============================================================

async def search_jobs(
    city: str,
    job_role: str = "",
):

    query = (
        f"{city} {job_role} jobs hiring "
        "salary employment opportunities"
    )

    return await tavily_search(query)


# ============================================================
# WEATHER
# ============================================================

async def current_weather(city: str):

    return await call_tool(
        "get_current_weather",
        {
            "city": city,
        },
    )


async def forecast(city: str):

    return await call_tool(
        "get_forecast",
        {
            "city": city,
        },
    )


# ============================================================
# TRANSPORTATION
# ============================================================

async def search_transportation(city: str):

    query = (
        f"{city} public transportation "
        "metro bus commute neighborhoods "
        "transportation cost"
    )

    return await tavily_search(query)