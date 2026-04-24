"""Configuration management using pydantic-settings."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    discord_token: str
    command_prefix: str = "!"
    log_level: str = "INFO"

    # LLM settings
    llm_provider: str = "ollama"
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"

    # AWS Bedrock settings
    aws_region: str = "us-east-1"
    bedrock_model: str = "anthropic.claude-3-5-sonnet-20241022-v2:0"

    # Memory settings
    memory_enabled: bool = True
    memory_context_limit: int = 10

    # Database settings
    postgres_url: str = "postgresql://singleton:singleton@localhost/singleton"
    chroma_host: str = "http://localhost:8000"

    # Embedding settings
    embedding_model: str = "all-MiniLM-L6-v2"


def get_settings() -> Settings:
    """Load and return application settings."""
    return Settings()  # type: ignore[call-arg]
