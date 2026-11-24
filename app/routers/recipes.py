from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.models.author import Author
from app.models.ingredient import Ingredient
from app.models.recipe import Recipe, RecipeIngredient
from app.schemas.recipe import (
    RecipeCreate,
    RecipeIngredientCreate,
    RecipeIngredientResponse,
    RecipeIngredientUpdate,
    RecipeResponse,
    RecipeUpdate,
    ScaledIngredientResponse,
    ScaledRecipeResponse,
)

router = APIRouter(prefix="/recipes", tags=["Recipes"])

DBSession = Annotated[Session, Depends(get_db)]

MAX_SERVINGS = 90


def _check_title_unique(db: Session, author_id: int, title: str, exclude_recipe_id: int | None = None) -> None:
    query = db.query(Recipe).filter(
        Recipe.author_id == author_id,
        func.lower(func.trim(Recipe.title)) == title.strip().lower(),
    )
    if exclude_recipe_id is not None:
        query = query.filter(Recipe.id != exclude_recipe_id)
    if query.first():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Author already has a recipe with this title",
        )


@router.post("", response_model=RecipeResponse, status_code=status.HTTP_201_CREATED)
def create_recipe(data: RecipeCreate, db: DBSession):
    if db.get(Author, data.author_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Author not found")
    _check_title_unique(db, data.author_id, data.title)
    recipe = Recipe(
        title=data.title.strip(),
        description=data.description,
        preparation_time=data.preparation_time,
        servings=data.servings,
        category_id=data.category_id,
        author_id=data.author_id,
        difficulty=data.difficulty,
    )
    db.add(recipe)
    db.commit()
    db.refresh(recipe)
    return recipe


@router.get("", response_model=list[RecipeResponse])
def list_recipes(
    db: DBSession,
    title: str | None = Query(default=None),
    category_id: int | None = Query(default=None),
    max_preparation_time: int | None = Query(default=None),
):
    query = db.query(Recipe)
    if title is not None:
        query = query.filter(Recipe.title.ilike(f"%{title}%"))
    if category_id is not None:
        query = query.filter(Recipe.category_id == category_id)
    if max_preparation_time is not None:
        query = query.filter(Recipe.preparation_time <= max_preparation_time)
    return query.all()


@router.get("/{recipe_id}", response_model=RecipeResponse)
def get_recipe(recipe_id: int, db: DBSession):
    recipe = db.get(Recipe, recipe_id)
    if recipe is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    return recipe


@router.put("/{recipe_id}", response_model=RecipeResponse)
def update_recipe(recipe_id: int, data: RecipeUpdate, db: DBSession):
    recipe = db.get(Recipe, recipe_id)
    if recipe is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    if data.title is not None:
        _check_title_unique(db, recipe.author_id, data.title, exclude_recipe_id=recipe_id)
        recipe.title = data.title.strip()
    if data.description is not None:
        recipe.description = data.description
    if data.preparation_time is not None:
        recipe.preparation_time = data.preparation_time
    if data.servings is not None:
        recipe.servings = data.servings
    if data.category_id is not None:
        recipe.category_id = data.category_id
    if data.difficulty is not None:
        recipe.difficulty = data.difficulty
    db.commit()
    db.refresh(recipe)
    return recipe


@router.delete("/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recipe(recipe_id: int, db: DBSession):
    recipe = db.get(Recipe, recipe_id)
    if recipe is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    db.delete(recipe)
    db.commit()


@router.get("/{recipe_id}/ingredients", response_model=list[RecipeIngredientResponse])
def get_recipe_ingredients(recipe_id: int, db: DBSession):
    if db.get(Recipe, recipe_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    recipe_ingredients = (
        db.query(RecipeIngredient)
        .filter(RecipeIngredient.recipe_id == recipe_id)
        .all()
    )
    return [
        RecipeIngredientResponse(
            ingredient_id=ri.ingredient_id,
            ingredient_name=ri.ingredient.name,
            quantity=ri.quantity,
            unit=ri.unit,
        )
        for ri in recipe_ingredients
    ]


@router.post(
    "/{recipe_id}/ingredients",
    response_model=RecipeIngredientResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_ingredient_to_recipe(recipe_id: int, data: RecipeIngredientCreate, db: DBSession):
    if db.get(Recipe, recipe_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    if db.get(Ingredient, data.ingredient_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ingredient not found")
    existing = db.get(RecipeIngredient, (recipe_id, data.ingredient_id))
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ingredient already added to this recipe",
        )
    ri = RecipeIngredient(
        recipe_id=recipe_id,
        ingredient_id=data.ingredient_id,
        quantity=data.quantity,
        unit=data.unit,
    )
    db.add(ri)
    try:
        db.commit()
        db.refresh(ri)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ingredient already added to this recipe",
        )
    return RecipeIngredientResponse(
        ingredient_id=ri.ingredient_id,
        ingredient_name=ri.ingredient.name,
        quantity=ri.quantity,
        unit=ri.unit,
    )


@router.put(
    "/{recipe_id}/ingredients/{ingredient_id}",
    response_model=RecipeIngredientResponse,
)
def update_recipe_ingredient(
    recipe_id: int, ingredient_id: int, data: RecipeIngredientUpdate, db: DBSession
):
    ri = db.get(RecipeIngredient, (recipe_id, ingredient_id))
    if ri is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ingredient not found in this recipe",
        )
    ri.quantity = data.quantity
    ri.unit = data.unit
    db.commit()
    db.refresh(ri)
    return RecipeIngredientResponse(
        ingredient_id=ri.ingredient_id,
        ingredient_name=ri.ingredient.name,
        quantity=ri.quantity,
        unit=ri.unit,
    )


@router.delete(
    "/{recipe_id}/ingredients/{ingredient_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def remove_ingredient_from_recipe(recipe_id: int, ingredient_id: int, db: DBSession):
    ri = db.get(RecipeIngredient, (recipe_id, ingredient_id))
    if ri is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ingredient not found in this recipe",
        )
    db.delete(ri)
    db.commit()


@router.get("/{recipe_id}/scaled", response_model=ScaledRecipeResponse)
def get_scaled_recipe(
    recipe_id: int,
    db: DBSession,
    servings: int = Query(..., gt=0),
):
    if servings > MAX_SERVINGS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Maximum allowed servings is {MAX_SERVINGS}",
        )
    recipe = db.get(Recipe, recipe_id)
    if recipe is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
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
