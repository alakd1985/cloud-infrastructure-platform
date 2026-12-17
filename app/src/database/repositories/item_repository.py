from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from app.src.database.database import SessionLocal
from app.src.database.models.item import Item


class ItemRepository:
    """Handles CRUD operations for items in PostgreSQL."""

    def __init__(self, session_factory: sessionmaker = SessionLocal):
        self.session_factory = session_factory

    def create(self, name: str, description: str) -> Item:
        with self.session_factory.begin() as session:
            item = Item(
                name=name,
                description=description,
            )
            session.add(item)
            session.flush()
            session.refresh(item)

        return item

    def get_all(self) -> list[Item]:
        statement = select(Item).order_by(Item.id)

        with self.session_factory() as session:
            return list(session.execute(statement).scalars().all())

    def get_by_id(self, item_id: int) -> Optional[Item]:
        with self.session_factory() as session:
            return session.get(Item, item_id)

    def update(
        self,
        item_id: int,
        name: str,
        description: str,
    ) -> Optional[Item]:
        with self.session_factory.begin() as session:
            item = session.get(Item, item_id)

            if item is None:
                return None

            item.name = name
            item.description = description
            session.flush()
            session.refresh(item)

        return item

    def delete(self, item_id: int) -> bool:
        with self.session_factory.begin() as session:
            item = session.get(Item, item_id)

            if item is None:
                return False

            session.delete(item)

        return True
