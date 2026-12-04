"""Application settings, read from environment variables."""
import os

SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-secret-change-me")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))

_database_url = os.getenv("DATABASE_URL", "sqlite:///./expenses.db")
# Some hosts hand out "postgres://..." URLs, which SQLAlchemy 2.x no longer accepts.
if _database_url.startswith("postgres://"):
    _database_url = _database_url.replace("postgres://", "postgresql://", 1)
DATABASE_URL = _database_url
