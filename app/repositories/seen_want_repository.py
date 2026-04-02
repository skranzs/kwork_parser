"""Репозиторий: какие want_id уже видели."""

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import SeenWant


class SeenWantRepository:
    """Доступ к таблице seen_wants."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def exists(self, want_id: int) -> bool:
        stmt = select(SeenWant.want_id).where(SeenWant.want_id == want_id).limit(1)
        result = await self._session.execute(stmt)
        return result.scalar_one_or_none() is not None

    async def count_all(self) -> int:
        stmt = select(func.count()).select_from(SeenWant)
        result = await self._session.execute(stmt)
        return int(result.scalar_one())

    async def add(self, want_id: int) -> None:
        self._session.add(SeenWant(want_id=want_id))
