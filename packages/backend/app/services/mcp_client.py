import json
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from app.core.config import settings


def _server_params() -> StdioServerParameters:
    server_dir = settings.MCP_SERVER_DIR
    if not server_dir:
        server_dir = str(
            Path(__file__).resolve().parents[3] / "mcp_server"
        )

    env = os.environ.copy()
    env["DATABASE_URL"] = settings.DATABASE_URL

    args = settings.MCP_SERVER_ARGS
    if isinstance(args, str):
        args = args.split()

    return StdioServerParameters(
        command=settings.MCP_SERVER_COMMAND,
        args=args,
        cwd=server_dir,
        env=env,
    )


@asynccontextmanager
async def mcp_session():
    """Open a short-lived MCP stdio session."""
    params = _server_params()
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            yield session


async def call_tool(name: str, arguments: dict[str, Any]) -> Any:
    """
    Call an MCP Tool and parse the JSON text content when possible.
    """
    async with mcp_session() as session:
        result = await session.call_tool(name, arguments)

        # MCP tool results usually come as content parts
        texts: list[str] = []
        for item in result.content:
            text = getattr(item, "text", None)
            if text is not None:
                texts.append(text)

        if not texts:
            return None

        payload = "\n".join(texts)
        try:
            return json.loads(payload)
        except json.JSONDecodeError:
            return payload