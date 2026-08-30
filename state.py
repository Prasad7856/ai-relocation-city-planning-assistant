from typing import Annotated, Any, TypedDict
import operator

from langchain_core.messages import AnyMessage


class RelocationState(TypedDict, total=False):

    messages: Annotated[
        list[AnyMessage],
        operator.add,
    ]

    user_id: str
    user_query: str

    relocation_constraints: dict[str, Any]

    selected_agents: list[str]

    supervisor_reasoning: str

    city_research: str
    housing_results: str
    cost_results: str
    commute_results: str
    lifestyle_results: str
    
    weather_results: dict[str, Any]
    # Structured planner response
    relocation_plan: dict[str, Any]

    # Structured approval request
    approval_request: dict[str, Any]

    human_feedback: str
    approved: bool

    # Structured final response
    final_response: dict[str, Any]

    llm_calls: int