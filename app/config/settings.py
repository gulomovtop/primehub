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

try:
    ADMIN_LOG_CHANNEL_ID: int = int(_require_env("ADMIN_LOG_CHANNEL_ID"))
except ValueError as exc:
    raise RuntimeError("ADMIN_LOG_CHANNEL_ID must be an integer") from exc

DATA_DIR: str = os.getenv("DATA_DIR", "/data")

# Static constants — placeholders, documented in README.md.
BOT_NAME = "PrimeHub"
SHOP_ADMIN_USERNAME = "suyuklibek"
SUPPORT_USERNAME = "suyuklibek"
PROOFS_CHANNEL = "primehub_proofs"
