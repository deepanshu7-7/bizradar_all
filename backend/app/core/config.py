import json
import os
from typing import List
from pydantic import BaseModel

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IS_VERCEL = bool(os.getenv("VERCEL"))
DEFAULT_DB_PATH = (
    "/tmp/bizradar.db"
    if IS_VERCEL
    else os.path.join(BASE_DIR, "bizradar.db").replace("\\", "/")
)


def _load_local_env_file() -> None:
    """Load key=value pairs from backend/.env into os.environ when unset."""
    env_path = os.path.join(BASE_DIR, ".env")
    if not os.path.exists(env_path):
        return
    with open(env_path, "r", encoding="utf-8") as fh:
        for raw_line in fh:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = val


def _normalize_database_url(raw_url: str) -> str:
    if raw_url.startswith("postgres://"):
        return "postgresql://" + raw_url[len("postgres://"):]
    return raw_url


def _parse_cors_origins(raw_origins: str | None) -> List[str]:
    defaults = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "*",
    ]
    if not raw_origins:
        return defaults
    raw_origins = raw_origins.strip()
    if raw_origins.startswith("["):
        try:
            parsed = json.loads(raw_origins)
            if isinstance(parsed, list):
                return [str(o).strip() for o in parsed if str(o).strip()]
        except json.JSONDecodeError:
            pass
    return [origin.strip() for origin in raw_origins.split(",") if origin.strip()]


_load_local_env_file()


class Settings(BaseModel):
    PROJECT_NAME: str = "BizRadar"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # Security
    SECRET_KEY: str = os.getenv(
        "SECRET_KEY", "bizradar-super-secret-jwt-signing-key-for-saas-platform-2026"
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60 * 24 * 7))

    # Database
    DATABASE_URL: str = _normalize_database_url(
        os.getenv("DATABASE_URL", f"sqlite:///{DEFAULT_DB_PATH}")
    )

    # Firebase
    FIREBASE_PROJECT_ID: str = os.getenv("FIREBASE_PROJECT_ID", "bizradar-saas")

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = _parse_cors_origins(os.getenv("BACKEND_CORS_ORIGINS"))


settings = Settings()
