from sqlalchemy import select
from sqlalchemy.orm import Session

from app.exceptions import ConflictError, DuplicationError, NotFound
from app.models.author import Author
from app.models.recipe import Recipe


def get_author_service() -> "AuthorService":
    return AuthorService()


class AuthorService:
    def _get(self, author_id: int, db_session: Session) -> Author:
        author = db_session.get(Author, author_id)
        if author is None:
            raise NotFound(f"Author with id {author_id} not found")
        return author

    def get_authors(self, db_session: Session) -> list[Author]:
        return db_session.scalars(select(Author)).all()

    def get_author(self, author_id: int, db_session: Session) -> Author:
        return self._get(author_id, db_session)

    def create_author(self, data: dict, db_session: Session) -> Author:
        existing = db_session.scalars(
            select(Author).where(Author.email == str(data["email"]).strip())
        ).one_or_none()
        if existing is not None:
            raise DuplicationError(f"Email '{data['email']}' already in use")
        author = Author(name=data["name"].strip(), email=str(data["email"]).strip())
        db_session.add(author)
        db_session.commit()
        db_session.refresh(author)
        return author

    def update_author(self, author_id: int, data: dict, db_session: Session) -> Author:
        author = self._get(author_id, db_session)
        if data.get("email") is not None:
            existing = db_session.scalars(
                select(Author)
                .where(Author.id != author_id)
                .where(Author.email == str(data["email"]).strip())
            ).one_or_none()
            if existing is not None:
                raise DuplicationError(f"Email '{data['email']}' already in use")
            author.email = str(data["email"]).strip()
        if data.get("name") is not None:
            author.name = data["name"].strip()
        db_session.commit()
        db_session.refresh(author)
        return author

    def delete_author(self, author_id: int, db_session: Session) -> None:
        author = self._get(author_id, db_session)
        has_recipes = db_session.scalars(
            select(Recipe).where(Recipe.author_id == author_id)
        ).first()
        if has_recipes is not None:
            raise ConflictError("Cannot delete author with existing recipes")
        db_session.delete(author)
        db_session.commit()

    def get_author_recipes(self, author_id: int, db_session: Session) -> list[Recipe]:
        self._get(author_id, db_session)
        return db_session.scalars(
            select(Recipe).where(Recipe.author_id == author_id)
        ).all()
