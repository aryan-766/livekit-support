"""
Configuration management for LiveKit Voice Agent & External Integrations.
"""

import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # LiveKit credentials
    LIVEKIT_URL: str = os.getenv("LIVEKIT_URL", "wss://your-project.livekit.cloud")
    LIVEKIT_API_KEY: str = os.getenv("LIVEKIT_API_KEY", "")
    LIVEKIT_API_SECRET: str = os.getenv("LIVEKIT_API_SECRET", "")

    # AI Model Keys
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    DEEPGRAM_API_KEY: str = os.getenv("DEEPGRAM_API_KEY", "")
    GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")

    # Zoho Desk CRM settings
    ZOHO_DESK_URL: str = os.getenv("ZOHO_DESK_URL", "https://desk.zoho.in/api/v1")
    ZOHO_ORG_ID: str = os.getenv("ZOHO_ORG_ID", "")
    ZOHO_CLIENT_ID: str = os.getenv("ZOHO_CLIENT_ID", "")
    ZOHO_CLIENT_SECRET: str = os.getenv("ZOHO_CLIENT_SECRET", "")
    ZOHO_REFRESH_TOKEN: str = os.getenv("ZOHO_REFRESH_TOKEN", "")

    # NimbusPost Aggregator settings
    NIMBUS_POST_EMAIL: str = os.getenv("NIMBUS_POST_EMAIL", "")
    NIMBUS_POST_PASSWORD: str = os.getenv("NIMBUS_POST_PASSWORD", "")

    # SAN Software SIP Trunking Settings
    SAN_SIP_SERVER_HOST: str = os.getenv("SAN_SIP_SERVER_HOST", "pbx.sansoftware.com")
    SAN_SIP_SERVER_PORT: int = int(os.getenv("SAN_SIP_SERVER_PORT", "5060"))
    SAN_SIP_USERNAME: str = os.getenv("SAN_SIP_USERNAME", "livekit_san_user")
    SAN_SIP_PASSWORD: str = os.getenv("SAN_SIP_PASSWORD", "")
    SAN_SIP_PHONE_NUMBER: str = os.getenv("SAN_SIP_PHONE_NUMBER", "+911145678900")
    LIVEKIT_SIP_URI: str = os.getenv("LIVEKIT_SIP_URI", "sip.livekit.cloud")

    # Local LLM (vLLM / Ollama hosted on AWS EC2) settings
    USE_LOCAL_LLM: bool = os.getenv("USE_LOCAL_LLM", "false").lower() == "true"
    LOCAL_LLM_URL: str = os.getenv("LOCAL_LLM_URL", "http://localhost:8000/v1")
    LOCAL_LLM_MODEL: str = os.getenv("LOCAL_LLM_MODEL", "meta-llama/Llama-3.1-8B-Instruct")

    # Agent Settings
    DEFAULT_LANGUAGE: str = "hi-IN"  # Default Hindi/Hinglish voice mode


settings = Settings()


