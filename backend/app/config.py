"""Configuration settings for AstroVoice backend."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables with validation."""

    # AWS
    AWS_REGION: str = "us-east-1"
    AWS_PROFILE: str | None = None
    BEDROCK_MODEL_ID: str = "us.anthropic.claude-opus-4-6-v1"

    # Server
    BACKEND_PORT: int = 8000
    BACKEND_HOST: str = "0.0.0.0"

    # Logging
    LOG_LEVEL: str = "INFO"

    # Voice (Nova Sonic)
    NOVA_SONIC_MODEL_ID: str = "amazon.nova-sonic-v1:0"
    NOVA_SONIC_VOICE: str = "ambre"  # French female voice
    NOVA_SONIC_REGION: str = "us-east-1"  # Nova Sonic availability

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
