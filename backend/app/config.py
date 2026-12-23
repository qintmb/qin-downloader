from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Qin Downloader"
    app_env: str = "development"
    cors_origins: str = "http://localhost:3000"
    redis_url: str = ""
    database_url: str = ""
    ip_hash_secret: str = "change-me-in-production"
    rate_limit_analyze: int = 10
    rate_limit_analyze_window: int = 60
    rate_limit_download: int = 5
    rate_limit_download_window: int = 600
    job_ttl_seconds: int = 900
    extraction_timeout: int = 120
    max_media_size_mb: int = 500
    temp_dir: str = "/tmp/social-downloader"
    trusted_proxy_ips: str = ""
    discord_bot_token: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore", case_sensitive=False)

    @property
    def allowed_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
