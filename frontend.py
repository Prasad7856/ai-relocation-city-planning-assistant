import uuid

import streamlit as st
from langchain_core.messages import HumanMessage
from langgraph.types import Command

from graph import app


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="AI Relocation & City Planning Assistant",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    /* =========================
       GLOBAL
       ========================= */

    .stApp {
        background: #f7f9fc;
    }

    .block-container {
        max-width: 1400px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
    }


    /* =========================
       HERO
       ========================= */

    .hero {
        padding: 32px;
        border-radius: 20px;
        background: linear-gradient(
            135deg,
            #0f172a,
            #1e293b,
            #334155
        );
        color: white;
        margin-bottom: 28px;
        border: 1px solid #334155;
    }

    .hero-title {
        font-size: 32px;
        font-weight: 750;
        margin-bottom: 10px;
        color: white;
    }

    .hero-subtitle {
        font-size: 15px;
        line-height: 1.7;
        color: #cbd5e1;
        max-width: 900px;
    }


    /* =========================
       CARDS
       ========================= */

    .card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 18px;
        margin-bottom: 14px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }

    .card-title {
        font-size: 16px;
        font-weight: 650;
        color: #0f172a;
        margin-bottom: 6px;
    }

    .card-description {
        font-size: 12px;
        color: #64748b;
        margin-bottom: 5px;
    }


    /* =========================
       METRICS
       ========================= */

    .metric-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 18px;
        text-align: center;
    }

    .metric-value {
        font-size: 25px;
        font-weight: 750;
        color: #0f172a;
    }

    .metric-label {
        font-size: 12px;
        color: #64748b;
        margin-top: 5px;
    }


    /* =========================
       AGENT CARDS
       ========================= */

    .agent-card {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 14px;
        text-align: center;
        min-height: 100px;
    }

    .agent-icon {
        font-size: 24px;
        margin-bottom: 5px;
    }

    .agent-name {
        font-size: 13px;
        font-weight: 650;
        color: #334155;
    }

    .agent-active {
        color: #16a34a;
        font-size: 12px;
        margin-top: 5px;
    }


    /* =========================
       SECTION TITLES
       ========================= */

    .section-title {
        font-size: 21px;
        font-weight: 720;
        color: #0f172a;
        margin-top: 28px;
        margin-bottom: 14px;
    }


    /* =========================
       APPROVAL
       ========================= */

    .approval-box {
        background: #fff7ed;
        border: 1px solid #fed7aa;
        border-radius: 14px;
        padding: 20px;
        margin-top: 15px;
        margin-bottom: 15px;
    }


    /* =========================
       FINAL RESULT
       ========================= */

    .final-box {
        background: white;
        border: 1px solid #cbd5e1;
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 4px 15px rgba(15, 23, 42, 0.05);
    }


    /* =========================
       SIDEBAR
       ========================= */

    [data-testid="stSidebar"] {
        background: white;
        border-right: 1px solid #e2e8f0;
    }


    /* =========================
       INPUT
       ========================= */

    textarea {
        border-radius: 12px !important;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# SESSION STATE
# ============================================================

if "thread_id" not in st.session_state:
    st.session_state.thread_id = (
        f"relocation_{uuid.uuid4().hex[:8]}"
    )

if "latest_result" not in st.session_state:
    st.session_state.latest_result = None

if "waiting_for_approval" not in st.session_state:
    st.session_state.waiting_for_approval = False

if "example_query" not in st.session_state:
    st.session_state.example_query = ""


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("## 🌍 Relocation AI")

    st.caption(
        "Multi-agent city research and relocation "
        "decision-support system."
    )

    st.divider()

    # --------------------------------------------------------
    # SESSION
    # --------------------------------------------------------

    st.markdown("### Session")

    user_id = st.text_input(
        "User ID",
        value="demo_user",
    )

    if st.button(
        "＋ New Planning Session",
        use_container_width=True,
    ):

        st.session_state.thread_id = (
            f"{user_id}_{uuid.uuid4().hex[:8]}"
        )

        st.session_state.latest_result = None
        st.session_state.waiting_for_approval = False
        st.session_state.example_query = ""

        st.rerun()

    st.caption("Session ID")

    st.code(
        st.session_state.thread_id,
        language="text",
    )

    st.divider()

    # --------------------------------------------------------
    # ARCHITECTURE
    # --------------------------------------------------------

    st.markdown("### 🤖 AI Architecture")

    st.caption("🧠 Supervisor Agent")

    st.caption("↳ ✈️ Transportation Intelligence")

    st.caption("↳ 🏠 Housing Research")

    st.caption("↳ 🌦️ Climate Intelligence")

    st.caption("↳ 💰 Cost Analysis")

    st.caption("↳ 🏙️ City Planning")

    st.caption("↳ 👤 Human Approval")

    st.divider()

    st.caption(
        "LangGraph • MCP • Real-Time APIs • LLM"
    )


# ============================================================
# HERO
# ============================================================

st.markdown(
    """
    <div style="
        background: linear-gradient(135deg, #0f172a, #334155);
        padding: 30px;
        border-radius: 18px;
        margin-bottom: 25px;
    ">

        <div style="
            font-size: 32px;
            font-weight: 700;
            color: white;
            margin-bottom: 10px;
        ">
            🌍 AI Relocation & City Planning Assistant
        </div>

        <div style="
            font-size: 15px;
            color: #cbd5e1;
            line-height: 1.6;
        ">
            Analyze cities, neighborhoods, housing, transportation,
            climate and cost of living using real-world data.
            Generate a practical relocation recommendation with
            human approval.
        </div>

    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# REQUEST SECTION
# ============================================================

st.markdown(
    '<div class="section-title">📍 What are you planning?</div>',
    unsafe_allow_html=True,
)

query = st.text_area(
    "Relocation request",
    value=st.session_state.example_query,
    placeholder=(
        "Example: I am moving from Pune to Bangalore for a "
        "software engineering job. Compare suitable areas to "
        "live, monthly cost, weather, public transportation "
        "and airport accessibility. My budget is ₹60,000/month."
    ),
    height=130,
    label_visibility="collapsed",
)


# ============================================================
# EXAMPLES
# ============================================================

st.markdown("**Try an example:**")

example_cols = st.columns(3)

examples = [
    (
        "🏙️ City Comparison",
        "Compare Pune and Bangalore for a software engineer earning ₹15 LPA."
    ),
    (
        "💰 Budget Planning",
        "Plan my relocation from Mumbai to Hyderabad with a ₹50,000 monthly budget."
    ),
    (
        "🌦️ Climate & Lifestyle",
        "Evaluate Bangalore for relocation considering weather, transport and cost of living."
    ),
]

for col, (title, example) in zip(
    example_cols,
    examples,
):

    with col:

        if st.button(
            title,
            use_container_width=True,
        ):

            st.session_state.example_query = example
            st.rerun()


# ============================================================
# CONFIG
# ============================================================

config = {
    "configurable": {
        "thread_id": st.session_state.thread_id
    }
}


# ============================================================
# START ANALYSIS
# ============================================================

st.markdown("")

if st.button(
    "🚀 Analyze City & Create Relocation Plan",
    type="primary",
    use_container_width=True,
):

    if not query.strip():

        st.warning(
            "Please describe your relocation requirement."
        )

    else:

        with st.status(
            "AI agents are analyzing your relocation request...",
            expanded=True,
        ):

            st.write(
                "🧠 Supervisor analyzing your requirements..."
            )

            st.write(
                "🤖 Selecting relevant specialist agents..."
            )

            st.write(
                "🌍 Gathering real-world city data..."
            )

            st.write(
                "📊 Comparing relocation factors..."
            )

            st.write(
                "📝 Preparing relocation recommendation..."
            )

            result = app.invoke(
                {
                    "messages": [
                        HumanMessage(content=query)
                    ],

                    "user_id": user_id,

                    "user_query": query,

                    "trip_constraints": {},

                    "selected_agents": [],

                    "supervisor_reasoning": "",

                    "flight_results": "",

                    "hotel_results": "",

                    "weather_results": "",

                    "budget_results": "",

                    "itinerary": "",

                    "approval_request": "",

                    "human_feedback": "",

                    "approved": False,

                    "final_response": "",

                    "llm_calls": 0,
                },
                config=config,
            )

        st.session_state.latest_result = result

        st.session_state.waiting_for_approval = (
            "__interrupt__" in result
        )

        st.rerun()


# ============================================================
# RESULTS
# ============================================================

result = st.session_state.get(
    "latest_result"
)


if result:

    # ========================================================
    # OVERVIEW
    # ========================================================

    st.markdown(
        '<div class="section-title">🧠 AI Planning Overview</div>',
        unsafe_allow_html=True,
    )

    selected_agents = result.get(
        "selected_agents",
        [],
    )

    overview_cols = st.columns(3)

    with overview_cols[0]:

        st.markdown(
            f"""
            <div class="metric-card">

                <div class="metric-value">
                    {len(selected_agents)}
                </div>

                <div class="metric-label">
                    Specialist Agents
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )

    with overview_cols[1]:

        st.markdown(
            f"""
            <div class="metric-card">

                <div class="metric-value">
                    {result.get("llm_calls", 0)}
                </div>

                <div class="metric-label">
                    LLM Calls
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )

    with overview_cols[2]:

        if st.session_state.waiting_for_approval:

            status = "Awaiting Human Review"
            icon = "⏳"

        else:

            status = "Analysis Complete"
            icon = "✓"

        st.markdown(
            f"""
            <div class="metric-card">

                <div class="metric-value">
                    {icon}
                </div>

                <div class="metric-label">
                    {status}
                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )


    # ========================================================
    # SUPERVISOR
    # ========================================================

    with st.expander(
        "🧠 Supervisor Decision",
        expanded=True,
    ):

        reasoning = result.get(
            "supervisor_reasoning",
            "No reasoning available.",
        )

        st.write(reasoning)

        st.markdown("**Specialists Activated**")

        agent_labels = {
            "flight_agent": (
                "✈️",
                "Transportation",
            ),
            "hotel_agent": (
                "🏠",
                "Housing & Areas",
            ),
            "weather_agent": (
                "🌦️",
                "Climate",
            ),
            "budget_agent": (
                "💰",
                "Cost Analysis",
            ),
            "itinerary_agent": (
                "🏙️",
                "City Planning",
            ),
        }

        agent_cols = st.columns(
            max(1, len(selected_agents))
        )

        for col, agent in zip(
            agent_cols,
            selected_agents,
        ):

            with col:

                icon, label = agent_labels.get(
                    agent,
                    ("🤖", agent),
                )

                st.markdown(
                    f"""
                    <div class="agent-card">

                        <div class="agent-icon">
                            {icon}
                        </div>

                        <div class="agent-name">
                            {label}
                        </div>

                        <div class="agent-active">
                            ✓ Completed
                        </div>

                    </div>
                    """,
                    unsafe_allow_html=True,
                )


    # ========================================================
    # RELOCATION REQUIREMENTS
    # ========================================================

    constraints = result.get(
        "trip_constraints",
        {},
    )

    if constraints:

        st.markdown(
            '<div class="section-title">📌 Relocation Requirements</div>',
            unsafe_allow_html=True,
        )

        constraint_cols = st.columns(4)

        values = [
            (
                "Destination",
                constraints.get(
                    "destination",
                    "Not specified",
                ),
            ),
            (
                "Origin",
                constraints.get(
                    "origin",
                    "Not specified",
                ),
            ),
            (
                "Budget",
                constraints.get(
                    "budget",
                    "Not specified",
                ),
            ),
            (
                "Lifestyle",
                constraints.get(
                    "travel_style",
                    "Not specified",
                ),
            ),
        ]

        for col, (label, value) in zip(
            constraint_cols,
            values,
        ):

            with col:

                st.markdown(
                    f"""
                    <div class="card">

                        <div class="card-description">
                            {label}
                        </div>

                        <div class="card-title">
                            {value}
                        </div>

                    </div>
                    """,
                    unsafe_allow_html=True,
                )


    # ========================================================
    # SPECIALIST ANALYSIS
    # ========================================================

    st.markdown(
        '<div class="section-title">🔍 Relocation Intelligence</div>',
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)


    # --------------------------------------------------------
    # LEFT
    # --------------------------------------------------------

    with col1:

        with st.expander(
            "✈️ Transportation & Airport Intelligence",
            expanded=True,
        ):

            flight = result.get(
                "flight_results",
                "",
            )

            if flight:

                st.markdown(flight)

            else:

                st.caption(
                    "Transportation analysis was not required."
                )


        with st.expander(
            "🌦️ Climate & Weather Intelligence",
            expanded=True,
        ):

            weather = result.get(
                "weather_results",
                "",
            )

            if weather:

                st.markdown(weather)

            else:

                st.caption(
                    "Climate analysis was not required."
                )


    # --------------------------------------------------------
    # RIGHT
    # --------------------------------------------------------

    with col2:

        with st.expander(
            "🏠 Housing & Neighborhood Research",
            expanded=True,
        ):

            hotel = result.get(
                "hotel_results",
                "",
            )

            if hotel:

                st.markdown(hotel)

            else:

                st.caption(
                    "Housing analysis was not required."
                )


        with st.expander(
            "💰 Cost of Living & Budget",
            expanded=True,
        ):

            budget = result.get(
                "budget_results",
                "",
            )

            if budget:

                st.markdown(budget)

            else:

                st.caption(
                    "Budget analysis was not required."
                )


    # ========================================================
    # DRAFT RELOCATION PLAN
    # ========================================================

    st.markdown(
        '<div class="section-title">🏙️ Draft Relocation Plan</div>',
        unsafe_allow_html=True,
    )

    if "__interrupt__" in result:

        interrupt_data = result[
            "__interrupt__"
        ][0].value

        draft = interrupt_data.get(
            "draft_itinerary",
            "",
        )

    else:

        draft = result.get(
            "itinerary",
            "",
        )

    if draft:

        st.markdown(
            '<div class="card">',
            unsafe_allow_html=True,
        )

        st.markdown(draft)

        st.markdown(
            "</div>",
            unsafe_allow_html=True,
        )

    else:

        st.info(
            "No draft relocation plan was generated."
        )


# ============================================================
# HUMAN APPROVAL
# ============================================================

if st.session_state.get(
    "waiting_for_approval"
):

    st.markdown(
        '<div class="section-title">👤 Human Review</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="approval-box">

        <b>Human-in-the-loop checkpoint</b>

        <br><br>

        Review the AI-generated relocation recommendation
        before the system produces the final result.

        </div>
        """,
        unsafe_allow_html=True,
    )

    approved = st.radio(
        "Decision",
        [
            "Approve plan",
            "Request revision",
        ],
        horizontal=True,
    )

    feedback = st.text_area(
        "Feedback",
        placeholder=(
            "Example: Prioritize areas near metro stations "
            "and reduce the monthly housing budget."
        ),
        disabled=approved == "Approve plan",
    )

    if st.button(
        "✅ Submit Review",
        type="primary",
        use_container_width=True,
    ):

        with st.spinner(
            "Preparing final relocation recommendation..."
        ):

            final_result = app.invoke(
                Command(
                    resume={
                        "approved": (
                            approved == "Approve plan"
                        ),
                        "feedback": feedback,
                    }
                ),
                config=config,
            )

        st.session_state.latest_result = final_result

        st.session_state.waiting_for_approval = False

        st.rerun()


# ============================================================
# FINAL RESPONSE
# ============================================================

final_result = st.session_state.get(
    "latest_result"
)


if (
    final_result
    and final_result.get("final_response")
):

    st.markdown(
        '<div class="section-title">🌍 Final Relocation Recommendation</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="final-box">',
        unsafe_allow_html=True,
    )

    st.markdown(
        final_result["final_response"]
    )

    st.markdown(
        "</div>",
        unsafe_allow_html=True,
    )

    st.success(
        "Final recommendation generated after human review."
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "AI Relocation & City Planning Assistant • "
    "LangGraph • MCP • Real-Time Data • "
    "Multi-Agent Architecture • Human-in-the-Loop"
)