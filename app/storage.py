"""Tiny JSON-file persistence for verified user IDs. Not a database."""

import asyncio
import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path

from app.config.settings import DATA_DIR

logger = logging.getLogger(__name__)

_FILE_PATH = Path(DATA_DIR) / "users.json"

_lock = asyncio.Lock()
_users: dict[str, dict] = {}


async def load() -> None:
    """Read the backing file into memory at startup, creating an empty one if missing."""
    global _users
    async with _lock:
        if not _FILE_PATH.exists():
            logger.warning("users.json not found at %s — starting from an empty store", _FILE_PATH)
            _users = {}
            await _try_write_locked()
            return

        try:
            _users = json.loads(_FILE_PATH.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            logger.warning("users.json at %s is invalid — starting from an empty store", _FILE_PATH, exc_info=True)
            _users = {}


async def _try_write_locked() -> None:
    """Write to disk, logging (not raising) on failure. Caller must hold _lock."""
    try:
        await _write_locked()
    except OSError:
        logger.exception("Failed to write %s — continuing with in-memory state only", _FILE_PATH)


def is_verified(user_id: int) -> bool:
    """In-memory lookup, no disk read."""
    return str(user_id) in _users


async def add_user(user_id: int, username: str | None, full_name: str, phone: str) -> bool:
    """Persist a verified user. Returns True if this was a new user, False if already present."""
    key = str(user_id)
    async with _lock:
        if key in _users:
            return False
        _users[key] = {
            "username": username,
            "full_name": full_name,
            "phone": phone,
            "verified_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        await _try_write_locked()
        return True


def all_user_ids() -> list[int]:
    """Return every persisted user's Telegram ID."""
    return [int(key) for key in _users]


async def _write_locked() -> None:
    """Atomically write the in-memory store to disk. Caller must hold _lock."""
    _FILE_PATH.parent.mkdir(parents=True, exist_ok=True)
    temp_path = _FILE_PATH.with_name(_FILE_PATH.name + ".tmp")
    temp_path.write_text(json.dumps(_users, indent=2), encoding="utf-8")
    os.replace(temp_path, _FILE_PATH)
