from pydantic import BaseModel, ConfigDict

from app.models.recipe import DifficultyEnum, UnitEnum


class RecipeCreate(BaseModel):
    title: str
    description: str | None = None
    preparation_time: int
    servings: int
    category_id: int | None = None
    author_id: int
    difficulty: DifficultyEnum | None = None


class RecipeUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    preparation_time: int | None = None
    servings: int | None = None
    category_id: int | None = None
    difficulty: DifficultyEnum | None = None


class RecipeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    preparation_time: int
    servings: int
    category_id: int | None
    author_id: int
    difficulty: DifficultyEnum | None


class RecipeIngredientCreate(BaseModel):
    ingredient_id: int
    quantity: float
    unit: UnitEnum


class RecipeIngredientUpdate(BaseModel):
    quantity: float
    unit: UnitEnum


class RecipeIngredientResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    ingredient_id: int
    ingredient_name: str
    quantity: float
    unit: UnitEnum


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
    difficulty: DifficultyEnum | None
    ingredients: list[ScaledIngredientResponse]
