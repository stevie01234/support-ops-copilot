from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from app.api import tickets, knowledge, runs
from app.core.config import settings
from app.db.session import init_db
from app.graph.workflow import build_copilot_graph
from app.graph.checkpoint import get_checkpoint_conn_string

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()

    conn_string = get_checkpoint_conn_string()

    async with AsyncPostgresSaver.from_conn_string(conn_string) as checkpointer:
        # Creates checkpoint tables if needed
        await checkpointer.setup()

        app.state.checkpointer = checkpointer
        app.state.copilot_graph = build_copilot_graph(checkpointer)
        
        yield


app = FastAPI(
    title="Support Operations Copilot",
    version="0.1.0",
    description="Backend API for the Support Operations Copilot project",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tickets.router, prefix="/api")
app.include_router(knowledge.router, prefix="/api")
app.include_router(runs.router, prefix="/api")

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "support-ops-backend"
    }