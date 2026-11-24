from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.exceptions import ConflictError, DuplicationError, NotFound
from app.models.ingredient import Ingredient
from app.models.recipe import Recipe, RecipeIngredient
from app.schemas.recipe import (
    RecipeIngredientResponse,
    ScaledIngredientResponse,
    ScaledRecipeResponse,
)

MAX_SERVINGS = 90


def get_recipe_service() -> "RecipeService":
    return RecipeService()


class RecipeService:
    def _get(self, recipe_id: int, db_session: Session) -> Recipe:
        recipe = db_session.get(Recipe, recipe_id)
        if recipe is None:
            raise NotFound(f"Recipe with id {recipe_id} not found")
        return recipe

    def _check_title_unique(
        self, author_id: int, title: str, db_session: Session, exclude_id: int | None = None
    ) -> None:
        query = select(Recipe).where(
            Recipe.author_id == author_id,
            func.lower(func.trim(Recipe.title)) == title.strip().lower(),
        )
        if exclude_id is not None:
            query = query.where(Recipe.id != exclude_id)
        existing = db_session.scalars(query).one_or_none()
        if existing is not None:
            raise DuplicationError("Author already has a recipe with this title")

    def get_recipes(
        self,
        db_session: Session,
        title: str | None = None,
        category_id: int | None = None,
        max_preparation_time: int | None = None,
    ) -> list[Recipe]:
        query = select(Recipe)
        if title is not None:
            query = query.where(Recipe.title.ilike(f"%{title}%"))
        if category_id is not None:
            query = query.where(Recipe.category_id == category_id)
        if max_preparation_time is not None:
            query = query.where(Recipe.preparation_time <= max_preparation_time)
        return db_session.scalars(query).all()

    def get_recipe(self, recipe_id: int, db_session: Session) -> Recipe:
        return self._get(recipe_id, db_session)

    def create_recipe(self, data: dict, db_session: Session) -> Recipe:
        from app.models.author import Author
        if db_session.get(Author, data["author_id"]) is None:
            raise NotFound(f"Author with id {data['author_id']} not found")
        self._check_title_unique(data["author_id"], data["title"], db_session)
        recipe = Recipe(
            title=data["title"].strip(),
            description=data.get("description"),
            preparation_time=data["preparation_time"],
            servings=data["servings"],
            category_id=data.get("category_id"),
            author_id=data["author_id"],
            difficulty=data.get("difficulty"),
        )
        db_session.add(recipe)
        db_session.commit()
        db_session.refresh(recipe)
        return recipe

    def update_recipe(self, recipe_id: int, data: dict, db_session: Session) -> Recipe:
        recipe = self._get(recipe_id, db_session)
        if data.get("title") is not None:
            self._check_title_unique(recipe.author_id, data["title"], db_session, exclude_id=recipe_id)
            recipe.title = data["title"].strip()
        if data.get("description") is not None:
            recipe.description = data["description"]
        if data.get("preparation_time") is not None:
            recipe.preparation_time = data["preparation_time"]
        if data.get("servings") is not None:
            recipe.servings = data["servings"]
        if data.get("category_id") is not None:
            recipe.category_id = data["category_id"]
        if data.get("difficulty") is not None:
            recipe.difficulty = data["difficulty"]
        db_session.commit()
        db_session.refresh(recipe)
        return recipe

    def delete_recipe(self, recipe_id: int, db_session: Session) -> None:
        recipe = self._get(recipe_id, db_session)
        db_session.delete(recipe)
        db_session.commit()

    def get_recipe_ingredients(
        self, recipe_id: int, db_session: Session
    ) -> list[RecipeIngredientResponse]:
        self._get(recipe_id, db_session)
        ris = db_session.scalars(
            select(RecipeIngredient).where(RecipeIngredient.recipe_id == recipe_id)
        ).all()
        return [
            RecipeIngredientResponse(
                ingredient_id=ri.ingredient_id,
                ingredient_name=ri.ingredient.name,
                quantity=ri.quantity,
                unit=ri.unit,
            )
            for ri in ris
        ]

    def add_ingredient(
        self, recipe_id: int, data: dict, db_session: Session
    ) -> RecipeIngredientResponse:
        self._get(recipe_id, db_session)
        if db_session.get(Ingredient, data["ingredient_id"]) is None:
            raise NotFound(f"Ingredient with id {data['ingredient_id']} not found")
        existing = db_session.get(RecipeIngredient, (recipe_id, data["ingredient_id"]))
        if existing is not None:
            raise DuplicationError("Ingredient already added to this recipe")
        ri = RecipeIngredient(
            recipe_id=recipe_id,
            ingredient_id=data["ingredient_id"],
            quantity=data["quantity"],
            unit=data["unit"],
        )
        db_session.add(ri)
        db_session.commit()
        db_session.refresh(ri)
        return RecipeIngredientResponse(
            ingredient_id=ri.ingredient_id,
            ingredient_name=ri.ingredient.name,
            quantity=ri.quantity,
            unit=ri.unit,
        )

    def update_ingredient(
        self, recipe_id: int, ingredient_id: int, data: dict, db_session: Session
    ) -> RecipeIngredientResponse:
        ri = db_session.get(RecipeIngredient, (recipe_id, ingredient_id))
        if ri is None:
            raise NotFound("Ingredient not found in this recipe")
        ri.quantity = data["quantity"]
        ri.unit = data["unit"]
        db_session.commit()
        db_session.refresh(ri)
        return RecipeIngredientResponse(
            ingredient_id=ri.ingredient_id,
            ingredient_name=ri.ingredient.name,
            quantity=ri.quantity,
            unit=ri.unit,
        )

    def remove_ingredient(
        self, recipe_id: int, ingredient_id: int, db_session: Session
    ) -> None:
        ri = db_session.get(RecipeIngredient, (recipe_id, ingredient_id))
        if ri is None:
            raise NotFound("Ingredient not found in this recipe")
        db_session.delete(ri)
        db_session.commit()

    def get_scaled_recipe(
        self, recipe_id: int, servings: int, db_session: Session
    ) -> ScaledRecipeResponse:
        if servings > MAX_SERVINGS:
            raise ConflictError(f"Maximum allowed servings is {MAX_SERVINGS}")
        recipe = self._get(recipe_id, db_session)
        factor = servings / recipe.servings
        scaled_ingredients = [
            ScaledIngredientResponse(
                ingredient_id=ri.ingredient_id,
                ingredient_name=ri.ingredient.name,
                quantity=round(ri.quantity * factor, 4),
                unit=ri.unit,
            )
            for ri in recipe.recipe_ingredients
        ]
        return ScaledRecipeResponse(
            id=recipe.id,
            title=recipe.title,
            description=recipe.description,
            preparation_time=recipe.preparation_time,
            servings=servings,
            category_id=recipe.category_id,
            author_id=recipe.author_id,
            difficulty=recipe.difficulty,
            ingredients=scaled_ingredients,
        )
