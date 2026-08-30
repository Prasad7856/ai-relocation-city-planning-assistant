import psycopg

from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph import END, START, StateGraph

from agents import (
    city_research_agent,
    housing_agent,
    cost_agent,
    commute_agent,
    lifestyle_agent,
    relocation_planner_agent,
    human_approval_agent,
    final_response_agent,
    supervisor_agent,
    weather_agent,
)

from config import DATABASE_URL
from state import RelocationState


AGENT_ORDER = [
    "city_research_agent",
    "housing_agent",
    "cost_agent",
    "commute_agent",
    "lifestyle_agent",
    "weather_agent",
    "relocation_planner_agent",
]


ROUTE_MAP = {
    "city_research_agent": "city_research_agent",
    "housing_agent": "housing_agent",
    "cost_agent": "cost_agent",
    "commute_agent": "commute_agent",
    "lifestyle_agent": "lifestyle_agent",
    "weather_agent": "weather_agent",
    "relocation_planner_agent": "relocation_planner_agent",
}


def _selected_agents(state: RelocationState) -> list[str]:

    selected = state.get("selected_agents", [])

    return [
        agent
        for agent in AGENT_ORDER
        if agent in selected
    ]


def route_from_supervisor(state: RelocationState) -> str:

    selected = _selected_agents(state)

    if selected:
        return selected[0]

    return "relocation_planner_agent"


def route_after_agent(current_agent: str):

    def route(state: RelocationState) -> str:

        selected = _selected_agents(state)

        current_index = AGENT_ORDER.index(
            current_agent
        )

        for next_agent in AGENT_ORDER[
            current_index + 1:
        ]:

            if next_agent in selected:
                return next_agent

        return "relocation_planner_agent"

    return route


def build_graph():

    graph = StateGraph(RelocationState)

    # --------------------------------------------------------
    # Nodes
    # --------------------------------------------------------

    graph.add_node(
        "supervisor",
        supervisor_agent,
    )

    graph.add_node(
        "city_research_agent",
        city_research_agent,
    )

    graph.add_node(
        "housing_agent",
        housing_agent,
    )

    graph.add_node(
        "cost_agent",
        cost_agent,
    )

    graph.add_node(
        "commute_agent",
        commute_agent,
    )

    graph.add_node(
        "lifestyle_agent",
        lifestyle_agent,
    )
    
    graph.add_node(
        "weather_agent",
         weather_agent,
    )

    graph.add_node(
        "relocation_planner_agent",
        relocation_planner_agent,
    )

    graph.add_node(
        "human_approval",
        human_approval_agent,
    )

    graph.add_node(
        "final_response",
        final_response_agent,
    )

    # --------------------------------------------------------
    # START
    # --------------------------------------------------------

    graph.add_edge(
        START,
        "supervisor",
    )

    # --------------------------------------------------------
    # Supervisor → First Specialist
    # --------------------------------------------------------

    graph.add_conditional_edges(
        "supervisor",
        route_from_supervisor,
        ROUTE_MAP,
    )

    # --------------------------------------------------------
    # Specialist Routing
    # --------------------------------------------------------

    graph.add_conditional_edges(
        "city_research_agent",
        route_after_agent(
            "city_research_agent"
        ),
        ROUTE_MAP,
    )

    graph.add_conditional_edges(
        "housing_agent",
        route_after_agent(
            "housing_agent"
        ),
        ROUTE_MAP,
    )

    graph.add_conditional_edges(
        "cost_agent",
        route_after_agent(
            "cost_agent"
        ),
        ROUTE_MAP,
    )

    graph.add_conditional_edges(
        "commute_agent",
        route_after_agent(
            "commute_agent"
        ),
        ROUTE_MAP,
    )

    graph.add_conditional_edges(
        "lifestyle_agent",
        route_after_agent(
            "lifestyle_agent"
        ),
        ROUTE_MAP,
    )
    
    graph.add_conditional_edges(
    "weather_agent",
    route_after_agent(
        "weather_agent"
    ),
    ROUTE_MAP,
)

    # --------------------------------------------------------
    # Planner → Human Approval
    # --------------------------------------------------------

    graph.add_edge(
        "relocation_planner_agent",
        "human_approval",
    )

    # --------------------------------------------------------
    # Human Approval → Final
    # --------------------------------------------------------

    graph.add_edge(
        "human_approval",
        "final_response",
    )

    graph.add_edge(
        "final_response",
        END,
    )

    # --------------------------------------------------------
    # PostgreSQL Checkpointer
    # --------------------------------------------------------

    if DATABASE_URL:

        conn = psycopg.connect(
            DATABASE_URL
        )

        checkpointer = PostgresSaver(
            conn
        )

        checkpointer.setup()

        return graph.compile(
            checkpointer=checkpointer
        )

    return graph.compile()


app = build_graph()