from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit
from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=Path(__file__).resolve().parents[1] / '.env', extra='ignore')
    firebase_project_id: str = ""
    database_url: str = 'postgresql+psycopg://vibranium:vibranium_dev@localhost:5432/vibranium'
    gemini_api_key: SecretStr = SecretStr('')
    tavily_api_key: SecretStr = SecretStr('')
    daily_ai_requests: int = 100
    gemini_model: str = 'gemini-2.5-flash'
    cors_origins: list[str] = ['http://localhost:5173', 'http://127.0.0.1:5173']

    @field_validator('cors_origins')
    @classmethod
    def validate_cors_origins(cls, origins: list[str]) -> list[str]:
        cleaned = [origin.rstrip('/') for origin in origins]
        if not cleaned or '*' in cleaned:
            raise ValueError('CORS origins must be explicit; wildcard is forbidden')
        for origin in cleaned:
            parsed = urlsplit(origin)
            local_http = parsed.scheme == 'http' and parsed.hostname in {'localhost', '127.0.0.1'}
            if parsed.scheme not in {'http', 'https'} or not parsed.hostname or parsed.username or parsed.password or parsed.path or parsed.query or parsed.fragment or (parsed.scheme == 'http' and not local_http):
                raise ValueError('CORS origins must be explicit HTTPS origins (HTTP is allowed only for localhost)')
        return cleaned

@lru_cache
def get_settings() -> Settings:
    return Settings()
