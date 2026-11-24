from sqlalchemy import select
from sqlalchemy.orm import Session

from app.exceptions import ConflictError, DuplicationError, NotFound
from app.models.category import Category


def get_category_service() -> "CategoryService":
    return CategoryService()


class CategoryService:
    def _get(self, category_id: int, db_session: Session) -> Category:
        category = db_session.get(Category, category_id)
        if category is None:
            raise NotFound(f"Category with id {category_id} not found")
        return category

    def get_categories(self, db_session: Session) -> list[Category]:
        return db_session.scalars(select(Category)).all()

    def get_category(self, category_id: int, db_session: Session) -> Category:
        return self._get(category_id, db_session)

    def create_category(self, data: dict, db_session: Session) -> Category:
        existing = db_session.scalars(
            select(Category).where(Category.name == data["name"].strip())
        ).one_or_none()
        if existing is not None:
            raise DuplicationError(f"Category '{data['name']}' already exists")
        category = Category(name=data["name"].strip())
        db_session.add(category)
        db_session.commit()
        db_session.refresh(category)
        return category

    def update_category(self, category_id: int, data: dict, db_session: Session) -> Category:
        category = self._get(category_id, db_session)
        if data.get("name") is not None:
            existing = db_session.scalars(
                select(Category)
                .where(Category.id != category_id)
                .where(Category.name == data["name"].strip())
            ).one_or_none()
            if existing is not None:
                raise DuplicationError(f"Category '{data['name']}' already exists")
            category.name = data["name"].strip()
        db_session.commit()
        db_session.refresh(category)
        return category

    def delete_category(self, category_id: int, db_session: Session) -> None:
        category = self._get(category_id, db_session)
        db_session.delete(category)
        db_session.commit()
