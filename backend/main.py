from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.history_db import create_history_table

from .routes import router


app = FastAPI(
    title="AI Relocation & City Planning Assistant",
    description="FastAPI backend for the LangGraph multi-agent relocation system",
    version="1.0.0",
)

create_history_table()


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)


# ============================================================
# ROUTES
# ============================================================

app.include_router(router)


# ============================================================
# HEALTH CHECK
# ============================================================

@app.get("/")
def root():

    return {
        "status": "online",
        "service": "AI Relocation & City Planning Assistant",
    }


@app.get("/health")
def health():

    return {
        "status": "healthy",
    }