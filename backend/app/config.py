import json
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Database
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_db: str = "marketplace"
    postgres_user: str = "marketplace"
    postgres_password: str = "changeme"

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def sync_database_url(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Storage
    storage_root: str = "/storage"

    # AI
    ai_provider: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llava"
    ollama_text_model: str = "mistral"
    openai_api_key: str = ""

    # eBay
    ebay_app_id: str = ""
    ebay_client_secret: str = ""
    ebay_environment: str = "production"

    # Export
    export_column_map_json: str = (
        '{"generated_title":"Title","generated_price":"Price",'
        '"generated_description":"Description","category":"Category","condition":"Condition"}'
    )
    fb_template_path: str = "/storage/templates/fb_marketplace_template.xlsx"

    @property
    def export_column_map(self) -> dict[str, str]:
        return json.loads(self.export_column_map_json)

    # Frontend
    next_public_api_url: str = "http://localhost:8000"
    frontend_url: str = "http://localhost:3000"

    # App
    debug: bool = False
    log_level: str = "info"


@lru_cache
def get_settings() -> Settings:
    return Settings()
