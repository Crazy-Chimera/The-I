"""Local persistent memory for The I (SQLite via SQLAlchemy)."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from sqlalchemy import Column, DateTime, Integer, String, Text, create_engine, select
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Base(DeclarativeBase):
    pass


class MemoryEntry(Base):
    __tablename__ = "memory"

    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(256), index=True, nullable=False)
    role = Column(String(64), default="system")
    content = Column(Text, nullable=False)
    meta = Column(Text, default="{}")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class MemoryStore:
    def __init__(self, db_path: str = "./data/memory.db", max_entries: int = 10000):
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(f"sqlite:///{db_path}", future=True)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine, future=True)
        self.max_entries = max_entries

    def add(self, key: str, content: str, role: str = "system", meta: dict[str, Any] | None = None) -> int:
        with self.Session() as session:
            entry = MemoryEntry(
                key=key,
                role=role,
                content=content,
                meta=json.dumps(meta or {}, ensure_ascii=False),
            )
            session.add(entry)
            session.commit()
            session.refresh(entry)
            self._trim(session)
            return entry.id

    def get(self, key: str, limit: int = 20) -> list[dict[str, Any]]:
        with self.Session() as session:
            stmt = (
                select(MemoryEntry)
                .where(MemoryEntry.key == key)
                .order_by(MemoryEntry.created_at.desc())
                .limit(limit)
            )
            rows = session.execute(stmt).scalars().all()
            return [
                {
                    "id": r.id,
                    "key": r.key,
                    "role": r.role,
                    "content": r.content,
                    "meta": json.loads(r.meta or "{}"),
                    "created_at": r.created_at.isoformat() if r.created_at else None,
                }
                for r in reversed(rows)
            ]

    def search(self, query: str, limit: int = 10) -> list[dict[str, Any]]:
        with self.Session() as session:
            stmt = (
                select(MemoryEntry)
                .where(MemoryEntry.content.contains(query))
                .order_by(MemoryEntry.created_at.desc())
                .limit(limit)
            )
            rows = session.execute(stmt).scalars().all()
            return [
                {
                    "id": r.id,
                    "key": r.key,
                    "role": r.role,
                    "content": r.content[:500],
                    "created_at": r.created_at.isoformat() if r.created_at else None,
                }
                for r in rows
            ]

    def _trim(self, session: Session) -> None:
        count = session.query(MemoryEntry).count()
        if count > self.max_entries:
            excess = count - self.max_entries
            old = (
                session.query(MemoryEntry)
                .order_by(MemoryEntry.created_at.asc())
                .limit(excess)
                .all()
            )
            for row in old:
                session.delete(row)
            session.commit()
