from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.recipe import (
    RecipeCreate,
    RecipeIngredientCreate,
    RecipeIngredientResponse,
    RecipeIngredientUpdate,
    RecipeResponse,
    RecipeUpdate,
    ScaledRecipeResponse,
)
from app.services.recipe_service import RecipeService, get_recipe_service

router = APIRouter(prefix="/recipes", tags=["Recipes"])


@router.post("", response_model=RecipeResponse, status_code=status.HTTP_201_CREATED)
def create_recipe(
    data: RecipeCreate,
    db_session: Session = Depends(get_db),
    recipe_service: RecipeService = Depends(get_recipe_service),
) -> RecipeResponse:
    return recipe_service.create_recipe(data.model_dump(), db_session)


@router.get("", response_model=list[RecipeResponse])
def list_recipes(
    db_session: Session = Depends(get_db),
    recipe_service: RecipeService = Depends(get_recipe_service),
    title: str | None = Query(default=None),
    category_id: int | None = Query(default=None),
    max_preparation_time: int | None = Query(default=None),
) -> list[RecipeResponse]:
    return recipe_service.get_recipes(db_session, title, category_id, max_preparation_time)


@router.get("/{recipe_id}", response_model=RecipeResponse)
def get_recipe(
    recipe_id: int,
    db_session: Session = Depends(get_db),
    recipe_service: RecipeService = Depends(get_recipe_service),
) -> RecipeResponse:
    return recipe_service.get_recipe(recipe_id, db_session)


@router.put("/{recipe_id}", response_model=RecipeResponse)
def update_recipe(
    recipe_id: int,
    data: RecipeUpdate,
    db_session: Session = Depends(get_db),
    recipe_service: RecipeService = Depends(get_recipe_service),
) -> RecipeResponse:
    return recipe_service.update_recipe(recipe_id, data.model_dump(), db_session)


@router.delete("/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recipe(
    recipe_id: int,
    db_session: Session = Depends(get_db),
    recipe_service: RecipeService = Depends(get_recipe_service),
) -> None:
    recipe_service.delete_recipe(recipe_id, db_session)


@router.get("/{recipe_id}/ingredients", response_model=list[RecipeIngredientResponse])
def get_recipe_ingredients(
    recipe_id: int,
    db_session: Session = Depends(get_db),
    recipe_service: RecipeService = Depends(get_recipe_service),
) -> list[RecipeIngredientResponse]:
    return recipe_service.get_recipe_ingredients(recipe_id, db_session)


@router.post(
    "/{recipe_id}/ingredients",
    response_model=RecipeIngredientResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_ingredient_to_recipe(
    recipe_id: int,
    data: RecipeIngredientCreate,
    db_session: Session = Depends(get_db),
    recipe_service: RecipeService = Depends(get_recipe_service),
) -> RecipeIngredientResponse:
    return recipe_service.add_ingredient(recipe_id, data.model_dump(), db_session)


@router.put(
    "/{recipe_id}/ingredients/{ingredient_id}",
    response_model=RecipeIngredientResponse,
)
def update_recipe_ingredient(
    recipe_id: int,
    ingredient_id: int,
    data: RecipeIngredientUpdate,
    db_session: Session = Depends(get_db),
    recipe_service: RecipeService = Depends(get_recipe_service),
) -> RecipeIngredientResponse:
    return recipe_service.update_ingredient(recipe_id, ingredient_id, data.model_dump(), db_session)


@router.delete(
    "/{recipe_id}/ingredients/{ingredient_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_ingredient_from_recipe(
    recipe_id: int,
    ingredient_id: int,
    db_session: Session = Depends(get_db),
    recipe_service: RecipeService = Depends(get_recipe_service),
) -> None:
    recipe_service.remove_ingredient(recipe_id, ingredient_id, db_session)


@router.get("/{recipe_id}/scaled", response_model=ScaledRecipeResponse)
def get_scaled_recipe(
    recipe_id: int,
    db_session: Session = Depends(get_db),
    recipe_service: RecipeService = Depends(get_recipe_service),
    servings: int = Query(..., gt=0),
) -> ScaledRecipeResponse:
    return recipe_service.get_scaled_recipe(recipe_id, servings, db_session)
