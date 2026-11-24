from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.ingredient import IngredientCreate, IngredientResponse, IngredientUpdate
from app.services.ingredient_service import IngredientService, get_ingredient_service

router = APIRouter(prefix="/ingredients", tags=["Ingredients"])


@router.post("", response_model=IngredientResponse, status_code=status.HTTP_201_CREATED)
def create_ingredient(
    data: IngredientCreate,
    db_session: Session = Depends(get_db),
    ingredient_service: IngredientService = Depends(get_ingredient_service),
) -> IngredientResponse:
    return ingredient_service.create_ingredient(data.model_dump(), db_session)


@router.get("", response_model=list[IngredientResponse])
def list_ingredients(
    db_session: Session = Depends(get_db),
    ingredient_service: IngredientService = Depends(get_ingredient_service),
) -> list[IngredientResponse]:
    return ingredient_service.get_ingredients(db_session)


@router.get("/{ingredient_id}", response_model=IngredientResponse)
def get_ingredient(
    ingredient_id: int,
    db_session: Session = Depends(get_db),
    ingredient_service: IngredientService = Depends(get_ingredient_service),
) -> IngredientResponse:
    return ingredient_service.get_ingredient(ingredient_id, db_session)


@router.put("/{ingredient_id}", response_model=IngredientResponse)
def update_ingredient(
    ingredient_id: int,
    data: IngredientUpdate,
    db_session: Session = Depends(get_db),
    ingredient_service: IngredientService = Depends(get_ingredient_service),
) -> IngredientResponse:
    return ingredient_service.update_ingredient(ingredient_id, data.model_dump(), db_session)


@router.delete("/{ingredient_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ingredient(
    ingredient_id: int,
    db_session: Session = Depends(get_db),
    ingredient_service: IngredientService = Depends(get_ingredient_service),
) -> None:
    ingredient_service.delete_ingredient(ingredient_id, db_session)
