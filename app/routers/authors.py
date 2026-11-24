from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.author import AuthorCreate, AuthorResponse, AuthorUpdate
from app.schemas.recipe import RecipeResponse
from app.services.author_service import AuthorService, get_author_service

router = APIRouter(prefix="/authors", tags=["Authors"])


@router.post("", response_model=AuthorResponse, status_code=status.HTTP_201_CREATED)
def create_author(
    data: AuthorCreate,
    db_session: Session = Depends(get_db),
    author_service: AuthorService = Depends(get_author_service),
) -> AuthorResponse:
    return author_service.create_author(data.model_dump(), db_session)


@router.get("", response_model=list[AuthorResponse])
def list_authors(
    db_session: Session = Depends(get_db),
    author_service: AuthorService = Depends(get_author_service),
) -> list[AuthorResponse]:
    return author_service.get_authors(db_session)


@router.get("/{author_id}", response_model=AuthorResponse)
def get_author(
    author_id: int,
    db_session: Session = Depends(get_db),
    author_service: AuthorService = Depends(get_author_service),
) -> AuthorResponse:
    return author_service.get_author(author_id, db_session)


@router.put("/{author_id}", response_model=AuthorResponse)
def update_author(
    author_id: int,
    data: AuthorUpdate,
    db_session: Session = Depends(get_db),
    author_service: AuthorService = Depends(get_author_service),
) -> AuthorResponse:
    return author_service.update_author(author_id, data.model_dump(), db_session)


@router.delete("/{author_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_author(
    author_id: int,
    db_session: Session = Depends(get_db),
    author_service: AuthorService = Depends(get_author_service),
) -> None:
    author_service.delete_author(author_id, db_session)


@router.get("/{author_id}/recipes", response_model=list[RecipeResponse])
def get_author_recipes(
    author_id: int,
    db_session: Session = Depends(get_db),
    author_service: AuthorService = Depends(get_author_service),
) -> list[RecipeResponse]:
    return author_service.get_author_recipes(author_id, db_session)
