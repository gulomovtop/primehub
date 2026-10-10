"""Environment-backed secrets and static constants for PrimeHub."""

import os

from dotenv import load_dotenv

load_dotenv()


def _require_env(name: str) -> str:
    """Return the environment variable or fail loudly at import time."""
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


BOT_TOKEN: str = _require_env("BOT_TOKEN")

_db_url = _require_env("DATABASE_URL")
for _prefix in ("postgres://", "postgresql://"):
    if _db_url.startswith(_prefix):
        _db_url = "postgresql+asyncpg://" + _db_url[len(_prefix):]
        break
DATABASE_URL: str = _db_url

try:
    ADMIN_IDS: set[int] = {int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()}
except ValueError as exc:
    raise RuntimeError("ADMIN_IDS must be comma-separated integers") from exc

# Static constants — placeholders, documented in README.md.
BOT_NAME = "PrimeHub"
SHOP_ADMIN_USERNAME = "suyuklibek"
SUPPORT_USERNAME = "suyuklibek"
PROOFS_CHANNEL = "primehub_proofs"
