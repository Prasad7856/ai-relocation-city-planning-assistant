from fastapi import APIRouter, HTTPException
from langgraph.types import Command

from graph import app as relocation_graph

from .schemas import (
    ApprovalRequest,
    RecommendationRequest,
)

import psycopg

from config import DATABASE_URL


router = APIRouter(
    prefix="/api",
    tags=["Relocation"],
)


# ============================================================
# START RECOMMENDATION
# ============================================================

@router.post("/recommend")
def create_recommendation(
    request: RecommendationRequest,
):

    thread_id = request.user_id

    initial_state = {
        "user_id": request.user_id,
        "user_query": request.user_query,
        "messages": [],
        "llm_calls": 0,
    }

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    try:

        result = relocation_graph.invoke(
            initial_state,
            config=config,
        )

        # ----------------------------------------------------
        # LangGraph human interrupt
        # ----------------------------------------------------

        interrupts = result.get("__interrupt__", [])

        if interrupts:

            interrupt_value = interrupts[0].value

            return {
                "status": "awaiting_approval",

                "thread_id": thread_id,

                "selected_agents": result.get(
                    "selected_agents",
                    [],
                ),

                "supervisor_reasoning": result.get(
                    "supervisor_reasoning",
                    "",
                ),

                "relocation_plan": result.get(
                    "relocation_plan",
                    None,
                ),

                "approval_required": True,

                "approval_request": interrupt_value,
            }

        # ----------------------------------------------------
        # Graph completed without interrupt
        # ----------------------------------------------------

        return {
            "status": "completed",

            "thread_id": thread_id,

            "selected_agents": result.get(
                "selected_agents",
                [],
            ),

            "supervisor_reasoning": result.get(
                "supervisor_reasoning",
                "",
            ),

            "relocation_plan": result.get(
                "relocation_plan",
                None,
            ),

            "final_response": result.get(
                "final_response",
                None,
            ),

            "approval_required": False,

            "approval_request": None,
        }

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )


# ============================================================
# HUMAN APPROVAL
# ============================================================

@router.post("/approve")
def approve_recommendation(
    request: ApprovalRequest,
):

    config = {
        "configurable": {
            "thread_id": request.thread_id,
        }
    }

    command = Command(
        resume={
            "approved": request.approved,
            "feedback": request.feedback or "",
        }
    )

    try:

        result = relocation_graph.invoke(
            command,
            config=config,
        )
        
         # ----------------------------------------------------
        # Save completed recommendation to history
        # ----------------------------------------------------

        
        if result.get("final_response"):

            save_history(
                thread_id=request.thread_id,

                # user_id=result.get(
                #     "user_id",
                #     "",
                # ),
                user_id=request.thread_id,

                user_query=result.get(
                    "user_query",
                    "",
                ),

                selected_agents=result.get(
                    "selected_agents",
                    [],
                ),

                relocation_plan=result.get(
                    "relocation_plan",
                    {},
                ),

                final_response=result.get(
                    "final_response",
                    {},
                ),

                approved=result.get(
                    "approved",
                    request.approved,
                ),
            )

        return {
            "status": "completed",

            "thread_id": request.thread_id,

            "selected_agents": result.get(
                "selected_agents",
                [],
            ),

            "relocation_plan": result.get(
                "relocation_plan",
                None,
            ),

            "final_response": result.get(
                "final_response",
                None,
            ),

            "approval_required": False,

            "approval_request": None,
        }

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )
        
# ============================================================
# HISTORY DATABASE
# ============================================================

def get_connection():

    if not DATABASE_URL:
        raise ValueError(
            "DATABASE_URL is not configured."
        )

    return psycopg.connect(DATABASE_URL)


def create_history_table():

    conn = get_connection()

    try:

        with conn.cursor() as cursor:

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS conversation_history (

                    id SERIAL PRIMARY KEY,

                    thread_id VARCHAR(255) NOT NULL,

                    user_id VARCHAR(255) NOT NULL,

                    user_query TEXT NOT NULL,

                    selected_agents JSONB DEFAULT '[]'::jsonb,

                    relocation_plan JSONB,

                    final_response JSONB,

                    approved BOOLEAN DEFAULT FALSE,

                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

        conn.commit()

    finally:
        conn.close()


def save_history(
    thread_id: str,
    user_id: str,
    user_query: str,
    selected_agents: list,
    relocation_plan: dict | None,
    final_response: dict | None,
    approved: bool,
):

    conn = get_connection()

    try:

        with conn.cursor() as cursor:

            cursor.execute(
                """
                INSERT INTO conversation_history (
                    thread_id,
                    user_id,
                    user_query,
                    selected_agents,
                    relocation_plan,
                    final_response,
                    approved
                )
                VALUES (
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s
                )
                RETURNING id
                """,
                (
                    thread_id,
                    user_id,
                    user_query,
                    psycopg.types.json.Json(
                        selected_agents
                    ),
                    psycopg.types.json.Json(
                        relocation_plan
                    )
                    if relocation_plan is not None
                    else None,
                    psycopg.types.json.Json(
                        final_response
                    )
                    if final_response is not None
                    else None,
                    approved,
                ),
            )

            history_id = cursor.fetchone()[0]

        conn.commit()

        return history_id

    finally:
        conn.close()


def get_history():

    conn = get_connection()

    try:

        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    id,
                    thread_id,
                    user_id,
                    user_query,
                    selected_agents,
                    relocation_plan,
                    final_response,
                    approved,
                    created_at
                FROM conversation_history
                ORDER BY created_at DESC
                """
            )

            return cursor.fetchall()

    finally:
        conn.close()


def get_history_by_id(history_id: int):

    conn = get_connection()

    try:

        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    id,
                    thread_id,
                    user_id,
                    user_query,
                    selected_agents,
                    relocation_plan,
                    final_response,
                    approved,
                    created_at
                FROM conversation_history
                WHERE id = %s
                """,
                (history_id,),
            )

            return cursor.fetchone()

    finally:
        conn.close()


# Create table when the application starts
create_history_table()


# ============================================================
# HISTORY API
# ============================================================

@router.get("/history")
def get_all_history():

    rows = get_history()

    return [
        {
            "id": row[0],
            "thread_id": row[1],
            "user_id": row[2],
            "user_query": row[3],
            "selected_agents": row[4],
            "relocation_plan": row[5],
            "final_response": row[6],
            "approved": row[7],
            "created_at": row[8],
        }
        for row in rows
    ]


@router.get("/history/{history_id}")
def get_history_detail(history_id: int):

    row = get_history_by_id(history_id)

    if row is None:

        raise HTTPException(
            status_code=404,
            detail="History not found.",
        )

    return {
        "id": row[0],
        "thread_id": row[1],
        "user_id": row[2],
        "user_query": row[3],
        "selected_agents": row[4],
        "relocation_plan": row[5],
        "final_response": row[6],
        "approved": row[7],
        "created_at": row[8],
    }