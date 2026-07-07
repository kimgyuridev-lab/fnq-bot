import os
from pathlib import Path

from dotenv import load_dotenv


load_dotenv()


BASE_DIR = Path(__file__).resolve().parents[3]


class Settings:
    app_name: str = "AlbaQ"
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./albaq.db")
    knowledge_path: Path = Path(os.getenv("KNOWLEDGE_PATH", str(BASE_DIR / "data.md")))
    gemini_api_key: str | None = os.getenv("GEMINI_API_KEY") or None
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-exp")


settings = Settings()
