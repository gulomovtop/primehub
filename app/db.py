"""PostgreSQL access: the single `users` table and its query helpers."""

from datetime import datetime, timezone

from sqlalchemy import BigInteger, Boolean, DateTime, String, func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.config.settings import DATABASE_URL

engine = create_async_engine(DATABASE_URL)
session_factory = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    telegram_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    username: Mapped[str | None] = mapped_column(String(64))
    is_blocked: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


async def register_user(telegram_id: int, username: str | None) -> None:
    """Create the user if the telegram_id is new; existing users are left untouched."""
    async with session_factory() as session:
        await session.execute(
            insert(User).values(telegram_id=telegram_id, username=username).on_conflict_do_nothing(index_elements=["telegram_id"])
        )
        await session.commit()


async def is_blocked(telegram_id: int) -> bool:
    async with session_factory() as session:
        result = await session.scalar(select(User.is_blocked).where(User.telegram_id == telegram_id))
        return bool(result)


async def get_user(telegram_id: int) -> User | None:
    async with session_factory() as session:
        return await session.scalar(select(User).where(User.telegram_id == telegram_id))


async def search_user(query: str) -> User | None:
    """Find a user by Telegram ID (digits) or username (with or without @)."""
    query = query.strip()
    if query.isdigit():
        return await get_user(int(query))
    async with session_factory() as session:
        return await session.scalar(
            select(User).where(func.lower(User.username) == query.removeprefix("@").lower())
        )


async def count_users(blocked_only: bool = False) -> int:
    stmt = select(func.count()).select_from(User)
    if blocked_only:
        stmt = stmt.where(User.is_blocked.is_(True))
    async with session_factory() as session:
        return await session.scalar(stmt)


async def count_users_this_month() -> int:
    now = datetime.now(timezone.utc)
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    async with session_factory() as session:
        return await session.scalar(select(func.count()).select_from(User).where(User.created_at >= month_start))


async def list_users(blocked_only: bool, page: int, per_page: int = 10) -> list[User]:
    stmt = select(User).order_by(User.id).limit(per_page).offset(page * per_page)
    if blocked_only:
        stmt = stmt.where(User.is_blocked.is_(True))
    async with session_factory() as session:
        return list((await session.scalars(stmt)).all())


async def set_blocked(telegram_id: int, blocked: bool) -> None:
    async with session_factory() as session:
        await session.execute(update(User).where(User.telegram_id == telegram_id).values(is_blocked=blocked))
        await session.commit()


async def recipient_ids() -> list[int]:
    """Telegram IDs of every non-blocked user."""
    async with session_factory() as session:
        return list((await session.scalars(select(User.telegram_id).where(User.is_blocked.is_(False)))).all())
