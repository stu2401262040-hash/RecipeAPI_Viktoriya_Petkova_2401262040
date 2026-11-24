from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.category import CategoryCreate, CategoryResponse, CategoryUpdate
from app.services.category_service import CategoryService, get_category_service

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    data: CategoryCreate,
    db_session: Session = Depends(get_db),
    category_service: CategoryService = Depends(get_category_service),
) -> CategoryResponse:
    return category_service.create_category(data.model_dump(), db_session)


@router.get("", response_model=list[CategoryResponse])
def list_categories(
    db_session: Session = Depends(get_db),
    category_service: CategoryService = Depends(get_category_service),
) -> list[CategoryResponse]:
    return category_service.get_categories(db_session)


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(
    category_id: int,
    db_session: Session = Depends(get_db),
    category_service: CategoryService = Depends(get_category_service),
) -> CategoryResponse:
    return category_service.get_category(category_id, db_session)


@router.put("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int,
    data: CategoryUpdate,
    db_session: Session = Depends(get_db),
    category_service: CategoryService = Depends(get_category_service),
) -> CategoryResponse:
    return category_service.update_category(category_id, data.model_dump(), db_session)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    category_id: int,
    db_session: Session = Depends(get_db),
    category_service: CategoryService = Depends(get_category_service),
) -> None:
    category_service.delete_category(category_id, db_session)
