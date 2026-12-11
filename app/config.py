import os
from datetime import timedelta
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "agrismart-dev-secret-key-2026-secure-32bytes")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "agrismart-jwt-secret-key-2026-secure-32bytes")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=12)

    # Use MySQL if DATABASE_URL is configured; otherwise fall back to local SQLite for zero-config execution
    _db_url = os.getenv("DATABASE_URL", "").strip()
    if _db_url:
        SQLALCHEMY_DATABASE_URI = _db_url
    else:
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'agrismart_local.db')}"

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB max upload

    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
    OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "").strip()
    CORS_ORIGINS = [
        o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://localhost:5175,http://127.0.0.1:5175").split(",") if o.strip()
    ]
