from sqlalchemy import select
from sqlalchemy.orm import Session

from app.exceptions import ConflictError, DuplicationError, NotFound
from app.models.ingredient import Ingredient
from app.models.recipe import RecipeIngredient


def get_ingredient_service() -> "IngredientService":
    return IngredientService()


class IngredientService:
    def _get(self, ingredient_id: int, db_session: Session) -> Ingredient:
        ingredient = db_session.get(Ingredient, ingredient_id)
        if ingredient is None:
            raise NotFound(f"Ingredient with id {ingredient_id} not found")
        return ingredient

    def get_ingredients(self, db_session: Session) -> list[Ingredient]:
        return db_session.scalars(select(Ingredient)).all()

    def get_ingredient(self, ingredient_id: int, db_session: Session) -> Ingredient:
        return self._get(ingredient_id, db_session)

    def create_ingredient(self, data: dict, db_session: Session) -> Ingredient:
        existing = db_session.scalars(
            select(Ingredient).where(Ingredient.name == data["name"].strip())
        ).one_or_none()
        if existing is not None:
            raise DuplicationError(f"Ingredient '{data['name']}' already exists")
        ingredient = Ingredient(name=data["name"].strip())
        db_session.add(ingredient)
        db_session.commit()
        db_session.refresh(ingredient)
        return ingredient

    def update_ingredient(self, ingredient_id: int, data: dict, db_session: Session) -> Ingredient:
        ingredient = self._get(ingredient_id, db_session)
        if data.get("name") is not None:
            existing = db_session.scalars(
                select(Ingredient)
                .where(Ingredient.id != ingredient_id)
                .where(Ingredient.name == data["name"].strip())
            ).one_or_none()
            if existing is not None:
                raise DuplicationError(f"Ingredient '{data['name']}' already exists")
            ingredient.name = data["name"].strip()
        db_session.commit()
        db_session.refresh(ingredient)
        return ingredient

    def delete_ingredient(self, ingredient_id: int, db_session: Session) -> None:
        ingredient = self._get(ingredient_id, db_session)
        used = db_session.scalars(
            select(RecipeIngredient).where(RecipeIngredient.ingredient_id == ingredient_id)
        ).first()
        if used is not None:
            raise ConflictError("Cannot delete ingredient that is used in a recipe")
        db_session.delete(ingredient)
        db_session.commit()
