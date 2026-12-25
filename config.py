"""Application configuration for Binisa Giri's full-stack portfolio."""

from __future__ import annotations

import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
STATIC_DIR = BASE_DIR / "static"

DB_PATH = Path(os.environ.get("PORTFOLIO_DB_PATH", str(DATA_DIR / "portfolio.db")))
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8000"))

# Admin credentials (change ADMIN_PASSWORD in production)
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "binisa")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "portfolio2026")

# Persistent local signing key if SECRET_KEY is not provided
def _load_secret_key() -> str:
    env_key = os.environ.get("SECRET_KEY")
    if env_key:
        return env_key
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    key_file = DATA_DIR / ".secret_key"
    if key_file.exists():
        stored = key_file.read_text(encoding="utf-8").strip()
        if len(stored) >= 32:
            return stored
    generated = secrets.token_hex(32)
    key_file.write_text(generated, encoding="utf-8")
    try:
        os.chmod(key_file, 0o600)
    except OSError:
        pass
    return generated


SECRET_KEY = _load_secret_key()
SESSION_COOKIE_NAME = "bg_portfolio_session"
SESSION_TTL_SECONDS = 60 * 60 * 24  # 24 hours
