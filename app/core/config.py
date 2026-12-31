from functools import lru_cache
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "HexaLens"
    http_timeout: float = Field(default=10.0, gt=0)
    gemini_api_key: SecretStr
    gemini_model: str = Field(default="gemini-3.5-flash-lite")
    mcp_url: str = "http://localhost:8001/mcp"
    mcp_model_call_limit: int = 4
    mcp_service_token: SecretStr | None = None
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()  # pyright: ignore[reportCallIssue]
