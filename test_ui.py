import uuid
import re
import html

import streamlit as st
from langchain_core.messages import HumanMessage
from langgraph.types import Command

from graph import app


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Relocation Planner",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ============================================================
# OUTPUT CLEANING
# ============================================================

def clean_output(value):
    """
    Safely clean LLM output before displaying it.

    Handles:
    - raw HTML
    - HTML code fences
    - markdown code fences
    - accidental HTML entities
    - None / empty values

    IMPORTANT:
    Never place raw LLM output inside unsafe_allow_html=True.
    """

    if value is None:
        return ""

    text = str(value).strip()

    if not text:
        return ""

    # Remove markdown code fences.
    text = re.sub(
        r"```(?:html|HTML|markdown|md)?\s*",
        "",
        text,
    )

    text = re.sub(
        r"```\s*$",
        "",
        text,
    )

    # Remove common HTML structures.
    text = re.sub(
        r"<br\s*/?>",
        "\n",
        text,
        flags=re.IGNORECASE,
    )

    text = re.sub(
        r"</(p|div|section|article|li|h1|h2|h3|h4|tr)>",
        "\n",
        text,
        flags=re.IGNORECASE,
    )

    text = re.sub(
        r"<li[^>]*>",
        "- ",
        text,
        flags=re.IGNORECASE,
    )

    # Remove remaining HTML tags.
    text = re.sub(
        r"<[^>]+>",
        "",
        text,
    )

    # Decode HTML entities.
    text = html.unescape(text)

    # Remove excessive blank lines.
    text = re.sub(
        r"\n{3,}",
        "\n\n",
        text,
    )

    return text.strip()


def display_output(value):
    """
    Render AI output safely as Markdown.

    HTML is intentionally disabled.
    """

    cleaned = clean_output(value)

    if cleaned:
        st.markdown(
            cleaned,
            unsafe_allow_html=False,
        )

    return cleaned


def format_constraint_value(value):
    """
    Convert constraint values into readable UI text.
    """

    if value is None:
        return ""

    if isinstance(value, list):
        return ", ".join(
            str(item) for item in value
        )

    if isinstance(value, dict):
        return ", ".join(
            f"{k}: {v}"
            for k, v in value.items()
        )

    return str(value)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
<style>

@import url(
'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
);


/* ============================================================
   GLOBAL
   ============================================================ */

html,
body,
.stApp {

    font-family: 'Inter', sans-serif;

    background:
        radial-gradient(
            circle at 10% 0%,
            rgba(37, 99, 235, 0.10),
            transparent 32%
        ),
        radial-gradient(
            circle at 90% 20%,
            rgba(14, 165, 233, 0.08),
            transparent 30%
        ),
        #070b12;

    color: #e8eef7;
}


/* ============================================================
   MAIN CONTAINER
   ============================================================ */

.block-container {

    max-width: 1180px;

    padding-top: 2rem;
    padding-bottom: 3rem;
}


/* ============================================================
   HIDE STREAMLIT CHROME
   ============================================================ */

#MainMenu,
footer,
header {

    visibility: hidden;
}


/* ============================================================
   HERO
   ============================================================ */

.hero-wrapper {
    position: relative;
    width: 100%;
    height: 430px;
    overflow: hidden;
    border-radius: 24px;
    margin-bottom: 28px;
    border: 1px solid rgba(255,255,255,0.08);
    background: #101820;
}

.hero-image {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
}

.hero-overlay {
    position: absolute;
    inset: 0;
    background:
        linear-gradient(
            90deg,
            rgba(5,12,20,0.92) 0%,
            rgba(5,12,20,0.68) 42%,
            rgba(5,12,20,0.25) 100%
        ),
        linear-gradient(
            0deg,
            rgba(5,12,20,0.75) 0%,
            transparent 60%
        );
}

.hero-content {
    position: relative;
    z-index: 2;
    height: 100%;
    max-width: 760px;
    padding: 70px 60px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.hero-pill {
    display: inline-block;
    width: fit-content;
    padding: 7px 14px;
    margin-bottom: 18px;

    border: 1px solid rgba(110,180,255,0.35);
    border-radius: 999px;

    background: rgba(40,110,180,0.15);

    color: #8bc7ff;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.14em;
}

.hero-title {
    color: #ffffff;
    font-size: clamp(2.4rem, 5vw, 4.3rem);
    line-height: 1.05;
    font-weight: 700;
    letter-spacing: -0.04em;
    margin-bottom: 20px;
}

.hero-description {
    max-width: 650px;

    color: #c8d8e8;
    font-size: 1.05rem;
    line-height: 1.75;

    margin-bottom: 24px;
}

.hero-note {
    color: #9bb9d3;
    font-size: 0.86rem;
    font-weight: 500;
}

/* Mobile */

@media (max-width: 768px) {

    .hero-wrapper {
        height: 430px;
        border-radius: 18px;
    }

    .hero-content {
        padding: 40px 28px;
    }

    .hero-title {
        font-size: 2.5rem;
    }

    .hero-description {
        font-size: 0.95rem;
    }

    .hero-note {
        line-height: 2;
    }
}


/* ============================================================
   SECTION TITLE
   ============================================================ */

.section-title {

    display: flex;

    align-items: center;

    gap: 0.65rem;

    margin: 2rem 0 1rem;

    color: #f1f5f9;

    font-size: 1.15rem;

    font-weight: 700;
}


.section-subtitle {

    color: #71859b;

    font-size: 0.82rem;

    margin-top: -0.65rem;

    margin-bottom: 1rem;
}


/* ============================================================
   INPUT
   ============================================================ */

.input-wrapper {

    background:
        linear-gradient(
            145deg,
            #0d1622,
            #09111b
        );

    border: 1px solid #1b2b3e;

    border-radius: 20px;

    padding: 1rem;

    box-shadow:
        0 12px 35px rgba(0,0,0,0.18);
}


.stTextArea textarea {

    background: #0a111a !important;

    border: 1px solid #203247 !important;

    border-radius: 14px !important;

    color: #edf5ff !important;

    font-size: 0.96rem !important;

    line-height: 1.6 !important;

    resize: none !important;
}


.stTextArea textarea:focus {

    border-color: #3b82f6 !important;

    box-shadow:
        0 0 0 2px rgba(59,130,246,0.15) !important;
}


.stTextArea textarea::placeholder {

    color: #50657a !important;
}


/* ============================================================
   BUTTONS
   ============================================================ */

div[data-testid="stButton"] > button {

    border-radius: 12px !important;

    border: 1px solid #263b52 !important;

    background: #0d1825 !important;

    color: #dce9f7 !important;

    font-weight: 600 !important;

    transition:
        transform 0.2s ease,
        border-color 0.2s ease,
        background 0.2s ease !important;
}


div[data-testid="stButton"] > button:hover {

    transform: translateY(-1px) !important;

    border-color: #3b82f6 !important;

    background: #102238 !important;
}


/* Primary button */

div[data-testid="stButton"] > button[kind="primary"] {

    background:
        linear-gradient(
            135deg,
            #2563eb,
            #1d4ed8
        ) !important;

    border: none !important;

    color: #ffffff !important;

    box-shadow:
        0 8px 25px rgba(37,99,235,0.25);
}


div[data-testid="stButton"] > button[kind="primary"]:hover {

    background:
        linear-gradient(
            135deg,
            #3b82f6,
            #2563eb
        ) !important;

    box-shadow:
        0 10px 30px rgba(37,99,235,0.38);
}


/* ============================================================
   QUICK SEARCH BUTTONS
   ============================================================ */

.quick-label {

    color: #73879c;

    font-size: 0.72rem;

    font-weight: 600;

    letter-spacing: 0.08em;

    text-transform: uppercase;

    margin: 0.8rem 0 0.5rem;
}


/* ============================================================
   REQUIREMENT CARDS
   ============================================================ */

.requirement-card {

    background:
        linear-gradient(
            145deg,
            #101c2a,
            #0b141f
        );

    border: 1px solid #1d3045;

    border-radius: 15px;

    padding: 1rem;

    min-height: 95px;

    margin-bottom: 0.7rem;
}


.requirement-label {

    color: #70869d;

    font-size: 0.68rem;

    font-weight: 700;

    text-transform: uppercase;

    letter-spacing: 0.08em;
}


.requirement-value {

    color: #eef6ff;

    font-size: 0.95rem;

    font-weight: 600;

    margin-top: 0.45rem;

    word-break: break-word;
}


/* ============================================================
   OVERVIEW METRICS
   ============================================================ */

div[data-testid="stMetric"] {

    background:
        linear-gradient(
            145deg,
            #101b29,
            #0b131e
        );

    border: 1px solid #1c2d41;

    border-radius: 15px;

    padding: 1rem;

}


div[data-testid="stMetricLabel"] {

    color: #71869c !important;
}


div[data-testid="stMetricValue"] {

    color: #eaf4ff !important;

    font-weight: 750 !important;
}


/* ============================================================
   RESULT CONTAINERS
   ============================================================ */

.result-panel {

    background:
        linear-gradient(
            145deg,
            rgba(16,28,42,0.92),
            rgba(9,17,27,0.95)
        );

    border: 1px solid #1c2d41;

    border-radius: 18px;

    padding: 1.35rem;

    min-height: 180px;

    box-shadow:
        0 10px 35px rgba(0,0,0,0.13);
}


.result-panel-title {

    color: #f1f7ff;

    font-size: 1rem;

    font-weight: 700;

    margin-bottom: 0.9rem;

    display: flex;

    align-items: center;

    gap: 0.45rem;
}


/* ============================================================
   TABS
   ============================================================ */

button[data-baseweb="tab"] {

    color: #7f94aa !important;

    font-weight: 600 !important;
}


button[data-baseweb="tab"][aria-selected="true"] {

    color: #93c5fd !important;
}


/* ============================================================
   EXPANDERS
   ============================================================ */

[data-testid="stExpander"] {

    background: #0c1622 !important;

    border: 1px solid #1c2d41 !important;

    border-radius: 14px !important;

    margin-bottom: 0.8rem;
}


[data-testid="stExpander"] summary {

    color: #e7f0fa !important;

    font-weight: 600 !important;
}


/* ============================================================
   FINAL RECOMMENDATION
   ============================================================ */

.final-wrapper {

    background:
        radial-gradient(
            circle at top right,
            rgba(37,99,235,0.18),
            transparent 35%
        ),
        linear-gradient(
            145deg,
            #0e1c2c,
            #09121d
        );

    border: 1px solid #284765;

    border-radius: 22px;

    padding: 1.8rem;

    margin-top: 1rem;

    box-shadow:
        0 18px 55px rgba(0,0,0,0.25);
}


.final-label {

    color: #60a5fa;

    font-size: 0.72rem;

    font-weight: 700;

    letter-spacing: 0.1em;

    text-transform: uppercase;

    margin-bottom: 0.8rem;
}


/* ============================================================
   APPROVAL
   ============================================================ */

.approval-wrapper {

    background:
        linear-gradient(
            145deg,
            #1a1710,
            #11100d
        );

    border: 1px solid #55451f;

    border-radius: 18px;

    padding: 1.4rem;

    margin-top: 1.5rem;
}


.approval-title {

    color: #f0d68e;

    font-size: 1rem;

    font-weight: 700;
}


.approval-text {

    color: #b9a979;

    font-size: 0.86rem;

    line-height: 1.6;

    margin-top: 0.5rem;
}


/* ============================================================
   STATUS
   ============================================================ */

.status-pill {

    display: inline-flex;

    align-items: center;

    gap: 0.4rem;

    padding: 6px 11px;

    border-radius: 999px;

    background: rgba(34,197,94,0.10);

    border: 1px solid rgba(34,197,94,0.22);

    color: #86efac;

    font-size: 0.72rem;

    font-weight: 700;
}


/* ============================================================
   ALERTS
   ============================================================ */

.stAlert {

    border-radius: 12px !important;
}


/* ============================================================
   SIDEBAR
   ============================================================ */

section[data-testid="stSidebar"] {

    background: #080e17 !important;

    border-right: 1px solid #162333 !important;
}


.sidebar-heading {

    color: #e8f1fa;

    font-size: 1rem;

    font-weight: 700;

    margin-bottom: 0.8rem;
}


.sidebar-description {

    color: #71869b;

    font-size: 0.8rem;

    line-height: 1.6;
}


/* ============================================================
   FOOTER
   ============================================================ */

.footer {

    text-align: center;

    color: #4f6377;

    font-size: 0.72rem;

    padding: 2rem 0 0.5rem;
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

    st.markdown(
        """
        <div class="sidebar-heading">
            🌍 Relocation Planner
        </div>

        <div class="sidebar-description">
            Plan your move with practical insights on
            neighborhoods, costs, transportation and
            everyday living.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")

    user_id = st.text_input(
        "Your name or ID",
        value="prasad_user",
    )

    if st.button(
        "＋ Start New Analysis",
        use_container_width=True,
    ):

        st.session_state.thread_id = (
            f"{user_id}_{uuid.uuid4().hex[:8]}"
        )

        st.session_state.latest_result = None

        st.session_state.waiting_for_approval = False

        st.session_state.example_query = ""

        st.rerun()

    st.markdown("---")

    st.markdown(
        """
        <div class="sidebar-heading">
            What you can ask
        </div>

        <div class="sidebar-description">
            • Find the best areas to live<br>
            • Compare monthly expenses<br>
            • Understand transportation<br>
            • Compare cities<br>
            • Evaluate lifestyle<br>
            • Build a practical moving plan
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# HERO
# ============================================================

st.markdown(
    """
    <div class="hero-wrapper">

        <img
            class="hero-image"
            src="https://images.unsplash.com/photo-1470770841072-f978cf4d019e?w=1600&q=85"
            alt="City"
        />

        <div class="hero-overlay"></div>

        <div class="hero-content">

            <div class="hero-pill">
                ✦ PLAN YOUR NEXT MOVE
            </div>

            <div class="hero-title">
                Find a city that fits your life.
            </div>

            <div class="hero-description">
                Tell us where you're moving, what matters to you,
                and your budget. We'll turn real-world information
                into a practical relocation plan.
            </div>

            <div class="hero-note">
                📍 Areas &nbsp; • &nbsp;
                💰 Living costs &nbsp; • &nbsp;
                🚇 Transportation &nbsp; • &nbsp;
                🌤️ Lifestyle
            </div>

        </div>

    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# REQUEST SECTION
# ============================================================

st.markdown(
    """
    <div class="section-title">
        ✨ Tell us about your move
    </div>

    <div class="section-subtitle">
        The more context you provide, the more useful your plan will be.
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# QUICK REQUESTS
# ============================================================

st.markdown(
    "<div class='quick-label'>Try an example</div>",
    unsafe_allow_html=True,
)


QUICK_REQUESTS = [

    (
        "🏙️ Pune → Bangalore",
        "I am relocating from Pune to Bangalore for a "
        "software engineering job. Analyze suitable areas, "
        "transportation, weather and monthly living costs. "
        "My monthly budget is ₹60,000."
    ),

    (
        "🌆 Mumbai → Hyderabad",
        "I am moving from Mumbai to Hyderabad with a "
        "monthly budget of ₹50,000. Analyze accommodation, "
        "transportation, weather and overall affordability."
    ),

    (
        "⚖️ Compare cities",
        "Compare Pune and Bangalore for a software engineer "
        "earning ₹15 LPA. Compare cost of living, accommodation, "
        "transportation, weather and lifestyle."
    ),

    (
        "🌤️ Evaluate Bangalore",
        "Evaluate Bangalore as a relocation destination for "
        "a software engineer considering weather, "
        "transportation, accommodation and cost of living."
    ),
]


quick_cols = st.columns(4)


for index, (label, query) in enumerate(
    QUICK_REQUESTS
):

    with quick_cols[index]:

        if st.button(
            label,
            key=f"quick_{index}",
            use_container_width=True,
        ):

            st.session_state.example_query = query

            st.rerun()


# ============================================================
# TEXT INPUT
# ============================================================

st.markdown(
    "<div class='input-wrapper'>",
    unsafe_allow_html=True,
)


user_query = st.text_area(
    "",
    value=st.session_state.example_query,
    placeholder=(
        "Example: I'm relocating from Pune to Bangalore "
        "for a software engineering job. My monthly budget "
        "is ₹60,000. Help me find suitable areas, understand "
        "transportation and estimate my monthly expenses."
    ),
    height=145,
    label_visibility="collapsed",
)


st.markdown(
    "</div>",
    unsafe_allow_html=True,
)


st.write("")


generate = st.button(
    "✨ Create My Relocation Plan",
    type="primary",
    use_container_width=True,
)


# ============================================================
# FRIENDLY PROGRESS LABELS
# ============================================================

PROGRESS_META = {

    "supervisor": (
        "🧠",
        "Planning Assistant",
    ),

    "city_research_agent": (
        "🏙️",
        "City Research",
    ),

    "housing_agent": (
        "🏠",
        "Housing Research",
    ),

    "cost_agent": (
        "💰",
        "Cost of Living",
    ),

    "commute_agent": (
        "🚇",
        "Transportation",
    ),

    "lifestyle_agent": (
        "🌆",
        "Lifestyle",
    ),

    "relocation_planner_agent": (
        "🗺️",
        "Relocation Plan",
    ),

    "human_approval": (
        "👤",
        "Human Review",
    ),

    "final_response": (
        "🌍",
        "Final Recommendation",
    ),
}


# ============================================================
# RUN GRAPH
# ============================================================

if generate:

    if not user_query.strip():

        st.warning(
            "Tell us a little about your move first."
        )

    else:

        config = {
            "configurable": {
                "thread_id": st.session_state.thread_id
            }
        }

        st.markdown(
            """
            <div class="section-title">
                ✨ Planning your move
            </div>
            """,
            unsafe_allow_html=True,
        )

        try:

            initial_state = {

                "messages": [
                    HumanMessage(
                        content=user_query
                    )
                ],

                "user_id": user_id,

                "user_query": user_query,

                "selected_agents": [],

                "relocation_constraints": {},

                "city_research": "",

                "housing_results": "",

                "cost_results": "",

                "commute_results": "",

                "lifestyle_results": "",

                "relocation_plan": "",

                "approval_request": "",

                "approved": False,

                "human_feedback": "",

                "final_response": "",

                "llm_calls": 0,
            }


            for chunk in app.stream(

                initial_state,

                config=config,

                stream_mode="updates",

            ):

                for node_name, state_update in chunk.items():

                    # --------------------------------------------
                    # LANGGRAPH INTERRUPT
                    # --------------------------------------------

                    if node_name == "__interrupt__":

                        st.info(
                            "👤 Your relocation plan is ready "
                            "for your review."
                        )

                        continue


                    icon, label = PROGRESS_META.get(
                        node_name,
                        ("✨", "Working on your relocation plan"),
                    )


                    with st.status(
                        f"{icon}  {label}",
                        state="complete",
                        expanded=False,
                    ):

                        # ----------------------------------------
                        # SUPERVISOR
                        # ----------------------------------------

                        if node_name == "supervisor_agent":

                            constraints = state_update.get(
                                "relocation_constraints",
                                {},
                            )

                            if constraints:

                                st.success(
                                    "Your relocation requirements "
                                    "have been understood."
                                )


                        # ----------------------------------------
                        # CITY
                        # ----------------------------------------

                        elif node_name == "city_research_agent":

                            text = state_update.get(
                                "city_research",
                                "",
                            )

                            if text:

                                display_output(text)


                        # ----------------------------------------
                        # HOUSING
                        # ----------------------------------------

                        elif node_name == "housing_agent":

                            text = state_update.get(
                                "housing_results",
                                "",
                            )

                            if text:

                                display_output(text)


                        # ----------------------------------------
                        # COST
                        # ----------------------------------------

                        elif node_name == "cost_agent":

                            text = state_update.get(
                                "cost_results",
                                "",
                            )

                            if text:

                                display_output(text)


                        # ----------------------------------------
                        # COMMUTE
                        # ----------------------------------------

                        elif node_name == "commute_agent":

                            text = state_update.get(
                                "commute_results",
                                "",
                            )

                            if text:

                                display_output(text)


                        # ----------------------------------------
                        # LIFESTYLE
                        # ----------------------------------------

                        elif node_name == "lifestyle_agent":

                            text = state_update.get(
                                "lifestyle_results",
                                "",
                            )

                            if text:

                                display_output(text)


                        # ----------------------------------------
                        # RELOCATION PLAN
                        # ----------------------------------------

                        elif node_name == "relocation_planner_agent":

                            text = state_update.get(
                                "relocation_plan",
                                "",
                            )

                            if text:

                                display_output(text)


                        # ----------------------------------------
                        # HUMAN APPROVAL
                        # ----------------------------------------

                        elif node_name == "__interrupt__":

                            interrupt_data = state_update

                            st.markdown(
                                """
                                <div class="approval-card">
                                    <div style="
                                        color:#e8d39a;
                                        font-weight:600;
                                        font-size:1rem;
                                    ">
                                        👤 Human Review Required
                                    </div>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )

                            # Extract actual interrupt payload
                            if isinstance(interrupt_data, (list, tuple)):
                                interrupt_value = interrupt_data[0]
                            else:
                                interrupt_value = interrupt_data

                            if hasattr(interrupt_value, "value"):
                                interrupt_value = interrupt_value.value

                            if isinstance(interrupt_value, dict):

                                question = interrupt_value.get(
                                    "question",
                                    "Please review the relocation recommendation."
                                )

                                draft_plan = interrupt_value.get(
                                    "draft_plan",
                                    ""
                                )

                                st.markdown(f"### {question}")

                                if draft_plan:
                                    st.markdown("#### Draft Relocation Plan")
                                    st.markdown(draft_plan)

                            continue


                        # ----------------------------------------
                        # FINAL RESPONSE
                        # ----------------------------------------

                        elif node_name == "final_response_agent":

                            text = state_update.get(
                                "final_response",
                                "",
                            )

                            if not text:

                                messages = state_update.get(
                                    "messages",
                                    [],
                                )

                                if messages:

                                    text = messages[-1].content


                            if text:

                                display_output(text)


            # ====================================================
            # GET FINAL STATE
            # ====================================================

            final_state = app.get_state(
                config
            )

            values = final_state.values

            st.session_state.latest_result = values

            st.session_state.waiting_for_approval = (
                bool(
                    values.get("approval_request")
                )
                and not values.get(
                    "approved",
                    False,
                )
                and not values.get(
                    "final_response"
                )
            )


        except Exception as e:

            st.error(
                "We couldn't complete the relocation analysis."
            )

            with st.expander(
                "Technical details",
                expanded=False,
            ):

                st.exception(e)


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
        """
        <div class="section-title">
            📊 Your relocation snapshot
        </div>
        """,
        unsafe_allow_html=True,
    )


    specialist_keys = [

        "city_research",

        "housing_results",

        "cost_results",

        "commute_results",

        "lifestyle_results",

    ]


    specialist_count = sum(

        bool(
            clean_output(
                result.get(key, "")
            )
        )

        for key in specialist_keys

    )


    constraints = result.get(
        "relocation_constraints",
        {},
    )


    target_city = (
        constraints.get("target_city")
        or constraints.get("destination")
        or "Your destination"
    )


    budget = (
        constraints.get("monthly_budget")
        or constraints.get("budget")
        or "Not specified"
    )


    if st.session_state.waiting_for_approval:

        status_text = "Review required"

    elif result.get("final_response"):

        status_text = "Ready"

    elif result.get("relocation_plan"):

        status_text = "Draft ready"

    else:

        status_text = "Processing"


    metric_cols = st.columns(4)


    with metric_cols[0]:

        st.metric(
            "Destination",
            str(target_city),
        )


    with metric_cols[1]:

        st.metric(
            "Monthly budget",
            str(budget),
        )


    with metric_cols[2]:

        st.metric(
            "Research areas",
            str(specialist_count),
        )


    with metric_cols[3]:

        st.metric(
            "Plan status",
            status_text,
        )


    # ========================================================
    # REQUIREMENTS
    # ========================================================

    if constraints:

        st.markdown(
            """
            <div class="section-title">
                📌 Your requirements
            </div>

            <div class="section-subtitle">
                The key details used to shape your recommendation.
            </div>
            """,
            unsafe_allow_html=True,
        )


        constraint_items = []


        for key, value in constraints.items():

            formatted = format_constraint_value(
                value
            ).strip()


            if not formatted:
                continue


            label = (
                key
                .replace("_", " ")
                .title()
            )


            constraint_items.append(
                (
                    label,
                    formatted,
                )
            )


        if constraint_items:

            cols = st.columns(
                min(
                    4,
                    len(constraint_items),
                )
            )


            for index, (label, value) in enumerate(
                constraint_items
            ):

                with cols[
                    index % len(cols)
                ]:

                    st.markdown(
                        f"""
                        <div class="requirement-card">

                            <div class="requirement-label">
                                {html.escape(label)}
                            </div>

                            <div class="requirement-value">
                                {html.escape(value)}
                            </div>

                        </div>
                        """,
                        unsafe_allow_html=True,
                    )


    # ========================================================
    # INSIGHTS
    # ========================================================

    st.markdown(
        """
        <div class="section-title">
            🔎 Your relocation insights
        </div>

        <div class="section-subtitle">
            Explore the information behind your recommendation.
        </div>
        """,
        unsafe_allow_html=True,
    )


    tab_city, tab_home, tab_money, tab_transport, tab_life = st.tabs(
        [
            "🏙️ Destination",
            "🏠 Areas to live",
            "💰 Monthly costs",
            "🚇 Getting around",
            "🌆 Lifestyle",
        ]
    )


    # ========================================================
    # CITY
    # ========================================================

    with tab_city:

        city_text = result.get(
            "city_research",
            "",
        )


        if city_text:

            display_output(city_text)

        else:

            st.info(
                "No destination research was returned."
            )


    # ========================================================
    # HOUSING
    # ========================================================

    with tab_home:

        housing_text = result.get(
            "housing_results",
            "",
        )


        if housing_text:

            display_output(housing_text)

        else:

            st.info(
                "No area or housing analysis was returned."
            )


    # ========================================================
    # COST
    # ========================================================

    with tab_money:

        cost_text = result.get(
            "cost_results",
            "",
        )


        if cost_text:

            display_output(cost_text)

        else:

            st.info(
                "No cost analysis was returned."
            )


    # ========================================================
    # TRANSPORT
    # ========================================================

    with tab_transport:

        commute_text = result.get(
            "commute_results",
            "",
        )


        if commute_text:

            display_output(commute_text)

        else:

            st.info(
                "No transportation analysis was returned."
            )


    # ========================================================
    # LIFESTYLE
    # ========================================================

    with tab_life:

        lifestyle_text = result.get(
            "lifestyle_results",
            "",
        )


        if lifestyle_text:

            display_output(lifestyle_text)

        else:

            st.info(
                "No lifestyle analysis was returned."
            )


    # ========================================================
    # DRAFT PLAN
    # ========================================================

    draft = result.get(
        "relocation_plan",
        "",
    )


    if draft:

        st.markdown(
            """
            <div class="section-title">
                🗺️ Your draft relocation plan
            </div>
            """,
            unsafe_allow_html=True,
        )


        st.markdown(
            """
            <div class="result-panel">
            """,
            unsafe_allow_html=True,
        )


        display_output(draft)


        st.markdown(
            "</div>",
            unsafe_allow_html=True,
        )


# ============================================================
# HUMAN APPROVAL
# ============================================================

if st.session_state.get(
    "waiting_for_approval"
):

    st.markdown(
        """
        <div class="section-title">
            👤 One last review
        </div>

        <div class="approval-wrapper">

            <div class="approval-title">
                Your relocation plan is ready.
            </div>

            <div class="approval-text">
                Review the draft above. You can approve it
                as-is or tell us what you'd like changed.
            </div>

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
        "What would you like to change?",
        placeholder=(
            "Example: Prioritize neighborhoods close to "
            "metro stations and keep the monthly cost "
            "within ₹60,000."
        ),
        disabled=(
            approved == "Approve plan"
        ),
    )


    if st.button(
        "✨ Finalize My Relocation Plan",
        type="primary",
        use_container_width=True,
    ):

        config = {
            "configurable": {
                "thread_id": st.session_state.thread_id
            }
        }


        with st.spinner(
            "Preparing your final recommendation..."
        ):

            try:

                app.invoke(
                    Command(
                        resume={
                            "approved": (
                                approved
                                == "Approve plan"
                            ),
                            "feedback": feedback,
                        }
                    ),
                    config=config,
                )


                current_state = app.get_state(
                    config
                )


                st.session_state.latest_result = (
                    current_state.values
                )


                st.session_state.waiting_for_approval = (
                    False
                )


                st.rerun()


            except Exception as e:

                st.error(
                    "We couldn't submit your review."
                )

                with st.expander(
                    "Technical details",
                    expanded=False,
                ):

                    st.exception(e)


# ============================================================
# FINAL RECOMMENDATION
# ============================================================

final_result = st.session_state.get(
    "latest_result"
)


final_response = ""


if final_result:

    final_response = clean_output(
        final_result.get(
            "final_response",
            "",
        )
    )


if final_response:

    st.markdown(
        """
        <div class="section-title">
            ✨ Your relocation recommendation
        </div>
        """,
        unsafe_allow_html=True,
    )


    st.markdown(
        """
        <div class="final-wrapper">

            <div class="final-label">
                PERSONALIZED RECOMMENDATION
            </div>

        </div>
        """,
        unsafe_allow_html=True,
    )


    # IMPORTANT:
    # Render AI output separately.
    # Never place it inside the HTML above.

    display_output(
        final_response
    )


    st.success(
        "Your relocation plan has been finalized."
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        Plan your move with confidence • Built for practical decisions
    </div>
    """,
    unsafe_allow_html=True,
)