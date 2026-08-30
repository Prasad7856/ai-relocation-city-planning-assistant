import asyncio
import json
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.types import interrupt

from config import get_llm
from mcp_client import (tavily_search, current_weather, forecast,)
from state import RelocationState

llm = get_llm()


# ============================================================
# LLM HELPERS
# ============================================================


def _llm_text(system: str, prompt: str) -> str:
    """Call the LLM with a small, focused prompt."""

    response = llm.invoke(
        [
            SystemMessage(content=system),
            HumanMessage(content=prompt),
        ]
    )

    return response.content.strip()


def _json_from_llm(text: str) -> dict:
    """Safely extract JSON from an LLM response."""

    try:
        start = text.index("{")
        end = text.rindex("}") + 1

        return json.loads(text[start:end])

    except (ValueError, json.JSONDecodeError) as exc:
        raise ValueError(f"Invalid JSON returned by LLM: {text}") from exc


def _search(query: str) -> str:
    """Run Tavily search and keep the context small."""

    result = asyncio.run(tavily_search(query))

    return str(result)[:5000]


# ============================================================
# SUPERVISOR AGENT
# ============================================================


def supervisor_agent(state: RelocationState):

    query = state["user_query"]

    prompt = f"""
You are the supervisor of a multi-agent AI relocation planning system.

Analyze the user's request and determine which specialist agents are required.

Available specialist agents:

1. city_research_agent
   - city overview
   - infrastructure
   - employment ecosystem
   - connectivity
   - advantages and disadvantages

2. housing_agent
   - neighborhoods
   - rent
   - accommodation
   - suitable residential areas

3. cost_agent
   - monthly living costs
   - rent
   - groceries
   - transportation
   - utilities
   - other expenses
   - budget feasibility

4. commute_agent
   - public transportation
   - metro
   - commute
   - connectivity
   - job-location accessibility

5. lifestyle_agent
   - safety
   - healthcare
   - recreation
   - lifestyle
   - quality of life

6. weather_agent
   - current weather
   - weather forecast
   - climate conditions

7. relocation_planner_agent
   - combines all selected specialist results
   - produces the final relocation recommendation

Rules:

- Always include relocation_planner_agent.
- Select ONLY the specialist agents relevant to the user's actual request.
- If the user asks about the city, city overview, infrastructure, employment, or general relocation information, select city_research_agent.
- If the user asks about housing, rent, neighborhoods, accommodation, or suitable residential areas, select housing_agent.
- If the user asks about cost, budget, expenses, groceries, utilities, or affordability, select cost_agent.
- If the user asks about transportation, commute, metro, public transport, or job-location accessibility, select commute_agent.
- If the user asks about safety, healthcare, recreation, lifestyle, or quality of life, select lifestyle_agent.
- If the user asks about weather, current weather, forecast, climate, temperature, rain, or similar weather-related information, select weather_agent.
- Select multiple specialist agents when the user's request requires multiple types of information.
- Do NOT select unrelated agents.
- The selected_agents array must contain ONLY agents relevant to the user's actual request.
- Do NOT copy the example selected_agents list below.
- relocation_planner_agent must always be included.
- relocation_planner_agent must be the LAST agent in selected_agents.
- Preserve the agent names exactly as provided.
- Do not create new agent names.

Return ONLY valid JSON in exactly this format:

{{
    "allowed": true,
    "reasoning": "Short explanation of why these agents were selected.",
    "selected_agents": [],
    "relocation_constraints": {{
        "origin_city": "",
        "target_city": "",
        "job_location": "",
        "monthly_budget": "",
        "preferred_areas": [],
        "priorities": []
    }}
}}

User request:
{query}
"""

    raw = _llm_text(
        "You are a routing supervisor. Return strict JSON only.",
        prompt,
    )

    parsed = _json_from_llm(raw)

    allowed_agents = {
        "city_research_agent",
        "housing_agent",
        "cost_agent",
        "commute_agent",
        "lifestyle_agent",
        "weather_agent",
        "relocation_planner_agent",
    }

    selected_agents = [
        agent
        for agent in parsed.get("selected_agents", [])
        if agent in allowed_agents
        and agent != "relocation_planner_agent"
    ]

    # Planner must always run last.
    selected_agents.append(
        "relocation_planner_agent"
    )

    return {
        "selected_agents": selected_agents,

        "relocation_constraints": parsed.get(
            "relocation_constraints",
            {},
        ),

        "supervisor_reasoning": parsed.get(
            "reasoning",
            "",
        ),

        "messages": [
            AIMessage(
                content=(
                    "Selected agents: "
                    + ", ".join(selected_agents)
                )
            )
        ],

        "llm_calls": state.get(
            "llm_calls",
            0
        ) + 1,
    }


# ============================================================
# CITY RESEARCH AGENT
# ============================================================


def city_research_agent(state: RelocationState):

    constraints = state.get("relocation_constraints", {})

    city = constraints.get("target_city", "")

    query = f"""
Current information about {city} for someone considering relocation.

Focus on:
- employment ecosystem
- infrastructure
- public services
- major business areas
- connectivity
- advantages
- disadvantages

Use recent and reliable sources.
"""

    research = _search(query)

    prompt = f"""
Summarize the following research about {city}.

Research:
{research}

Return only:

City:
Overview:
Key advantages:
Key concerns:
Employment:
Infrastructure:

Keep each section to 1-2 short sentences.
Do not invent information.
"""

    result = _llm_text(
        "You are a city research specialist.",
        prompt,
    )

    return {
        "city_research": result,
        "messages": [AIMessage(content="City research completed.")],
        "llm_calls": state.get("llm_calls", 0) + 1,
    }


# ============================================================
# HOUSING AGENT
# ============================================================


def housing_agent(state: RelocationState):

    constraints = state.get("relocation_constraints", {})

    city = constraints.get("target_city", "")
    budget = constraints.get("monthly_budget", "")
    preferences = constraints.get("preferred_areas", [])

    query = f"""
Find current housing information for {city}.

Monthly budget:
{budget}

Preferred areas:
{preferences}

Focus on:
- suitable neighborhoods
- approximate rent ranges
- apartment availability
- proximity to business areas
- neighborhood characteristics

Use recent information.
"""

    research = _search(query)

    prompt = f"""
Analyze this housing research.

Research:
{research}

Return:

Recommended areas:
1.
2.
3.

Rent range:
Best area for budget:
Best area for commute:
Main housing risks:

Keep the answer concise.
Do not invent exact listings or prices.
"""

    result = _llm_text(
        "You are a relocation housing specialist.",
        prompt,
    )

    return {
        "housing_results": result,
        "messages": [AIMessage(content="Housing research completed.")],
        "llm_calls": state.get("llm_calls", 0) + 1,
    }


# ============================================================
# COST OF LIVING AGENT
# ============================================================


def cost_agent(state: RelocationState):

    constraints = state.get("relocation_constraints", {})

    city = constraints.get("target_city", "")
    budget = constraints.get("monthly_budget", "")

    query = f"""
Current cost of living in {city}.

User monthly budget:
{budget}

Research:
- rent
- groceries
- transportation
- utilities
- internet
- healthcare
- entertainment

Provide realistic current ranges where available.
"""

    research = _search(query)

    prompt = f"""
Analyze the cost-of-living research.

Research:
{research}

Return:

Housing:
Food:
Transport:
Utilities:
Other:
Estimated monthly total:
Budget assessment:

Keep numbers as ranges.
Do not invent unsupported values.
"""

    result = _llm_text(
        "You are a practical cost-of-living analyst.",
        prompt,
    )

    return {
        "cost_results": result,
        "messages": [AIMessage(content="Cost analysis completed.")],
        "llm_calls": state.get("llm_calls", 0) + 1,
    }


# ============================================================
# COMMUTE AGENT
# ============================================================


def commute_agent(state: RelocationState):

    constraints = state.get("relocation_constraints", {})

    city = constraints.get("target_city", "")
    job_location = constraints.get("job_location", "")

    query = f"""
Analyze commuting in {city}.

Job location:
{job_location}

Focus on:
- metro/public transport
- major transit corridors
- typical commute patterns
- suitable residential areas
- connectivity

Use current information.
"""

    research = _search(query)

    prompt = f"""
Summarize commute research.

Research:
{research}

Return:

Best transport:
Best residential areas:
Expected commute:
Connectivity:
Main concerns:

Keep the response concise.
"""

    result = _llm_text(
        "You are a city mobility and commute specialist.",
        prompt,
    )

    return {
        "commute_results": result,
        "messages": [AIMessage(content="Commute analysis completed.")],
        "llm_calls": state.get("llm_calls", 0) + 1,
    }


# ============================================================
# LIFESTYLE AGENT
# ============================================================


def lifestyle_agent(state: RelocationState):

    constraints = state.get("relocation_constraints", {})

    city = constraints.get("target_city", "")
    priorities = constraints.get("priorities", [])

    query = f"""
Evaluate {city} for relocation.

User priorities:
{priorities}

Research:
- safety
- healthcare
- recreation
- restaurants
- shopping
- social activities
- quality of life
- important risks

Use current information.
"""

    research = _search(query)

    prompt = f"""
Summarize this lifestyle research.

Research:
{research}

Return:

Safety:
Healthcare:
Lifestyle:
Recreation:
Best suited for:
Main concerns:

Keep each section short.
Do not make unsupported claims.
"""

    result = _llm_text(
        "You are a lifestyle and quality-of-life analyst.",
        prompt,
    )

    return {
        "lifestyle_results": result,
        "messages": [AIMessage(content="Lifestyle analysis completed.")],
        "llm_calls": state.get("llm_calls", 0) + 1,
    }
    
# ============================================================
# Weather AGENT
# ============================================================

def weather_agent(state: RelocationState):

    constraints = state.get(
        "relocation_constraints",
        {}
    )

    city = constraints.get(
        "target_city",
        ""
    ).strip()

    # --------------------------------------------------------
    # Fallback: if supervisor did not extract target_city,
    # use the user's query to determine the city.
    # --------------------------------------------------------

    if not city:

        query = state.get(
            "user_query",
            ""
        )

        city_prompt = f"""
Extract the destination city from the following user request.

User request:
{query}

Return ONLY the city name.

If no city is mentioned, return an empty string.
"""

        city = _llm_text(
            "You extract city names from user requests.",
            city_prompt,
        ).strip()

    print("WEATHER CITY:", repr(city))

    # --------------------------------------------------------
    # Validate city
    # --------------------------------------------------------

    if not city:

        return {
            "weather_results": {
                "city": "",
                "current_weather": "No city was provided.",
                "forecast": "No city was provided.",
            },

            "messages": [
                AIMessage(
                    content="Weather information could not be fetched because no city was provided."
                )
            ],

            "llm_calls": state.get(
                "llm_calls",
                0
            ) + 1,
        }

    # --------------------------------------------------------
    # Current Weather
    # --------------------------------------------------------

    weather_data = asyncio.run(
        current_weather(city)
    )

    print("WEATHER DATA:", weather_data)

    # --------------------------------------------------------
    # Forecast
    # --------------------------------------------------------

    forecast_data = asyncio.run(
        forecast(city)
    )

    print("FORECAST DATA:", forecast_data)

    # --------------------------------------------------------
    # Return structured weather result
    # --------------------------------------------------------

    return {
        "weather_results": {
            "city": city,
            "current_weather": weather_data,
            "forecast": forecast_data,
        },

        "messages": [
            AIMessage(
                content="Weather information fetched."
            )
        ],

        "llm_calls": state.get(
            "llm_calls",
            0
        ) + 1,
    }

# ============================================================
# RELOCATION PLANNER AGENT
# ============================================================


def relocation_planner_agent(state: RelocationState):

    constraints = state.get(
        "relocation_constraints",
        {}
    )

    city_research = str(
        state.get("city_research", "")
    )[:3000]

    housing = str(
        state.get("housing_results", "")
    )[:3000]

    cost = str(
        state.get("cost_results", "")
    )[:3000]

    commute = str(
        state.get("commute_results", "")
    )[:2500]

    lifestyle = str(
        state.get("lifestyle_results", "")
    )[:2500]

    weather = state.get(
        "weather_results",
        {}
    )

    prompt = f"""
Create a concise, well-structured response to the user's request
based ONLY on the supplied agent research.

User request:
{state.get('user_query', '')}

Constraints:
{constraints}

City Research:
{city_research}

Housing:
{housing}

Cost:
{cost}

Commute:
{commute}

Lifestyle:
{lifestyle}

Weather:
{json.dumps(weather, indent=2)}

Return ONLY valid JSON.

Use exactly this structure:

{{
    "title": "",
    "summary": "",
    "sections": [
        {{
            "title": "",
            "items": [
                {{
                    "label": "",
                    "value": ""
                }}
            ]
        }}
    ],
    "recommendation": ""
}}

Rules:

- Return valid JSON only.
- Do not use Markdown.
- Do not include ```json.
- Answer the user's actual request.
- Use only the supplied agent research.
- Do not invent facts.
- Include ONLY sections relevant to the user's request.
- Do not create empty or irrelevant sections.
- If weather information is available and relevant, include it.
- If weather information is not relevant, do not include a weather section.
- If housing information is not available, do not create a housing section.
- If cost information is not available, do not create a cost section.
- If commute information is not available, do not create a commute section.
- If lifestyle information is not available, do not create a lifestyle section.
- Keep the response concise.
"""

    raw_result = _llm_text(
        "You are a senior AI response planner. "
        "Create a clean structured response based only on "
        "the available specialist-agent research. "
        "Return strictly valid JSON and nothing else.",
        prompt,
    )

    result = _json_from_llm(raw_result)

    approval_request = {
        "type": "structured_response",
        "message": "Please review the generated response.",
        "draft_plan": result,
    }

    return {
        "relocation_plan": result,
        "approval_request": approval_request,
        "messages": [
            AIMessage(
                content="Structured response created for review."
            )
        ],
        "llm_calls": state.get(
            "llm_calls",
            0
        ) + 1,
    }


# ============================================================
# HUMAN APPROVAL
# ============================================================


def human_approval_agent(state: RelocationState):

    feedback = interrupt(
        {
            "question": "Do you approve this relocation recommendation?",
            "draft_plan": state.get("relocation_plan", ""),
            "expected_response": {
                "approved": True,
                "feedback": "Optional feedback",
            },
        }
    )

    return {
        "approved": feedback["approved"],
        "human_feedback": feedback.get("feedback", ""),
        "messages": [AIMessage(content="Human review completed.")],
    }


# ============================================================
# FINAL RESPONSE AGENT
# ============================================================


def final_response_agent(state: RelocationState):

    if state.get("approved"):

        prompt = f"""
The human approved the following relocation recommendation.

Create the final user-facing relocation recommendation.

Approved plan:
{json.dumps(
    state.get("relocation_plan", {}),
    ensure_ascii=False,
    indent=2
)}

Return ONLY valid JSON using exactly this structure:

{{
    "target_city": "",
    "overall_assessment": "",
    "top_areas": [
        {{
            "name": "",
            "reason": ""
        }}
    ],
    "monthly_budget": {{
        "estimated_range": "",
        "budget_status": ""
    }},
    "commute": {{
        "best_option": "",
        "summary": ""
    }},
    "lifestyle": {{
        "best_fit": "",
        "summary": ""
    }},
    "key_risks": [],
    "recommendation": ""
}}

Requirements:
- Keep it concise.
- Preserve the information from the approved plan.
- Do not introduce new facts.
- Do not invent information.
- Return valid JSON only.
- Do not use Markdown.
- Do not include ```json.
"""

    else:

        prompt = f"""
Revise the relocation recommendation using the human feedback.

Original request:
{state.get('user_query', '')}

Current plan:
{json.dumps(
    state.get("relocation_plan", {}),
    ensure_ascii=False,
    indent=2
)}

Human feedback:
{state.get('human_feedback', '')}

Return ONLY valid JSON using exactly this structure:

{{
    "target_city": "",
    "overall_assessment": "",
    "top_areas": [
        {{
            "name": "",
            "reason": ""
        }}
    ],
    "monthly_budget": {{
        "estimated_range": "",
        "budget_status": ""
    }},
    "commute": {{
        "best_option": "",
        "summary": ""
    }},
    "lifestyle": {{
        "best_fit": "",
        "summary": ""
    }},
    "key_risks": [],
    "recommendation": ""
}}

Requirements:
- Apply the human feedback.
- Keep it concise.
- Do not introduce unsupported facts.
- Return valid JSON only.
- Do not use Markdown.
- Do not include ```json.
"""

    raw_result = _llm_text(
        "You are the final response editor for a relocation planning system. "
        "Return strictly valid JSON and nothing else.",
        prompt,
    )

    result = _json_from_llm(raw_result)

    return {
        "final_response": result,
        "messages": [AIMessage(content="Final relocation recommendation generated.")],
        "llm_calls": state.get("llm_calls", 0) + 1,
    }
