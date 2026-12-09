from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    LLM_PROVIDER: str = "auto"  # "gemini" | "openai" | "auto"
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-pro"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"

    GOOGLE_MAPS_API_KEY: str = ""
    OPENWEATHER_API_KEY: str = ""
    AMADEUS_CLIENT_ID: str = ""
    AMADEUS_CLIENT_SECRET: str = ""
    AMADEUS_ENV: str = "test"

    DATABASE_URL: str = "sqlite+aiosqlite:///./travel_planner.db"
    APP_ENV: str = "development"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"
    MAX_REVISION_ATTEMPTS: int = 2
    LOG_LEVEL: str = "INFO"

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def active_llm_provider(self) -> str:
        provider = self.LLM_PROVIDER.lower().strip()
        if provider == "gemini" and self.GEMINI_API_KEY:
            return "gemini"
        if provider == "openai" and self.OPENAI_API_KEY:
            return "openai"
        if provider == "auto":
            if self.GEMINI_API_KEY:
                return "gemini"
            if self.OPENAI_API_KEY:
                return "openai"
        return "none"


settings = Settings()
