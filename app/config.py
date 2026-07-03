"""
Centralized application configuration.

Reads all environment variables in one place so the rest of the codebase
never touches os.getenv() directly. Built on pydantic-settings, which means
type coercion and required-field validation happen automatically the moment
`Settings()` is instantiated — the app fails fast and loudly at import time
if something is missing or malformed, instead of failing silently mid-request.
"""
from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_ENV_FILE = Path(__file__).resolve().parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=_ENV_FILE, env_file_encoding="utf-8", extra="ignore")

    OPENWEATHER_API_KEY: str = Field(..., min_length=1, description="Required. From openweathermap.org/api")
    OPENWEATHER_BASE_URL: str = "https://api.openweathermap.org/data/2.5/weather"

    # Comma-separated list of allowed origins, e.g. "https://mysite.com,http://localhost:5500"
    # Defaults to a permissive local-dev setting so `git clone && run` still works out of the box.
    ALLOWED_ORIGINS_RAW: str = Field(
        "http://localhost:5500,http://127.0.0.1:5500", alias="ALLOWED_ORIGINS"
    )

    DATABASE_PATH: str = "weather.db"
    REQUEST_TIMEOUT_SECONDS: float = Field(5.0, gt=0, description="Must be a positive number")

    @field_validator("OPENWEATHER_API_KEY")
    @classmethod
    def _not_placeholder(cls, v: str) -> str:
        if v.strip().lower() in {"", "your_openweather_api_key_here"}:
            raise ValueError(
                "OPENWEATHER_API_KEY looks like the placeholder from .env.example. "
                "Replace it with your real OpenWeather API key."
            )
        return v

    @property
    def ALLOWED_ORIGINS(self) -> list[str]:
        # Trims whitespace around each origin so "a.com, b.com" doesn't
        # silently produce a CORS origin that never matches a real request.
        return [origin.strip() for origin in self.ALLOWED_ORIGINS_RAW.split(",") if origin.strip()]


settings = Settings()
