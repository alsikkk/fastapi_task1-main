from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    ORIGINS: str = "http://localhost:3000"
    PORT: int = 8000
    ROOT_PATH: str = "/api/v1"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    AUTH_ALGORITHM: str = "HS256"
    SECRET_KEY_AUTH: SecretStr

    SQLITE_DATABASE_PATH: str = "data/app.db"
    DJANGO_SQLITE_PATH: str = "data/db.sqlite3"

    LOG_LEVEL: str = "INFO"

    @property
    def sqlite_url(self) -> str:
        db_path = Path(self.SQLITE_DATABASE_PATH).resolve()
        return f"sqlite+aiosqlite:///{db_path.as_posix()}"

    @property
    def sqlite_sync_url(self) -> str:
        db_path = Path(self.SQLITE_DATABASE_PATH).resolve()
        return f"sqlite:///{db_path.as_posix()}"


settings = Settings()
