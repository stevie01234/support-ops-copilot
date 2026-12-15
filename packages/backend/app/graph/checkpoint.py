from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from app.core.config import settings

def get_checkpoint_conn_string() -> str :
    """
    AsyncPostgresSaver expects a psycopg-style URL.
    Convert from asyncpg SQLAlchemy URL if needed.
    """

    url = settings.DATABASE_URL

    # sqlalchemy async URL -> psycopg URL
    # postgresql+asyncpg://user:pass@host:5432/db
    # -> postgresql://user:pass@host:5432/db
    if url.startswith("postgresql+asyncpg://"):
        return url.replace("postgresql+asyncpg://", "postgresql://", 1)

    return url


async def setup_checkpoint() -> AsyncPostgresSaver:
    """
    Create and initialize the Postgres checkpointer.
    Called once during the app startup.
    """
    conn_string = get_checkpoint_conn_string()

    # get async context manager
    checkpointer = AsyncPostgresSaver.from_conn_string(conn_string)

    return checkpointer