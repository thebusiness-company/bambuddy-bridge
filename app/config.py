from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # In Docker, env vars come from compose env_file (../.env); locally ./.env is read.
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    inventree_url: str = "http://localhost:8081"
    inventree_api_token: str = ""
    bambuddy_url: str = "http://localhost:8000"
    bambuddy_api_key: str = ""

    default_fg_location_id: int = 24
    workshop_a_location_id: int = 25
    studio_b_location_id: int = 26
    scrap_location_id: int = 27
    rma_location_id: int = 28
    overhead_std_part_id: int = 15
    overhead_pro_part_id: int = 16

    db_path: str = "/app/data/bridge.db"
    upstream_timeout: float = 5.0


@lru_cache
def get_settings() -> Settings:
    return Settings()
