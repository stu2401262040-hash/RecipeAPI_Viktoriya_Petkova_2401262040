from pydantic import BaseModel

from app.models.recipe import UnitEnum


class RecipeCreate(BaseModel):
    title: str
    description: str | None = None
    preparation_time: int
    servings: int
    category_id: int | None = None
    author_id: int


class RecipeUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    preparation_time: int | None = None
    servings: int | None = None
    category_id: int | None = None


class RecipeResponse(BaseModel):
    id: int
    title: str
    description: str | None
    preparation_time: int
    servings: int
    category_id: int | None
    author_id: int

    model_config = {"from_attributes": True}


class RecipeIngredientCreate(BaseModel):
    ingredient_id: int
    quantity: float
    unit: UnitEnum


class RecipeIngredientUpdate(BaseModel):
    quantity: float
    unit: UnitEnum


class RecipeIngredientResponse(BaseModel):
    ingredient_id: int
    ingredient_name: str
    quantity: float
    unit: UnitEnum

    model_config = {"from_attributes": True}


class ScaledIngredientResponse(BaseModel):
    ingredient_id: int
    ingredient_name: str
    quantity: float
    unit: UnitEnum


class ScaledRecipeResponse(BaseModel):
    id: int
    title: str
    description: str | None
    preparation_time: int
    servings: int
    category_id: int | None
    author_id: int
    ingredients: list[ScaledIngredientResponse]
