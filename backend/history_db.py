import psycopg

from config import DATABASE_URL


def get_connection():
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL is not configured.")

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
                    psycopg.types.json.Json(selected_agents),
                    psycopg.types.json.Json(relocation_plan)
                    if relocation_plan is not None
                    else None,
                    psycopg.types.json.Json(final_response)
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

            rows = cursor.fetchall()

            return rows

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