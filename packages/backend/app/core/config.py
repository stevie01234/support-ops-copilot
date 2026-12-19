from pathlib import Path
from typing import Annotated
from pydantic import field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[4] / ".env"

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    DATABASE_URL: str = "postgresql+asyncpg://supportops:supportops@localhost:5432/supportops"
    ENVIRONMENT: str = "development"
    CORS_ORIGINS: Annotated[list[str], NoDecode] = ["http://localhost:5173"]

    ANTHROPIC_API_KEY: str | None = None

    MCP_SERVER_DIR: str | None = None
    MCP_SERVER_COMMAND: str = "python"
    MCP_SERVER_ARGS: str = "-m mcp_server"

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, value):
        if isinstance(value, str):
            # support for both comma-separated and single value
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value

settings = Settings()