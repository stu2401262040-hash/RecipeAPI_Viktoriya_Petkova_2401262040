from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.dependencies import get_db
from app.models.author import Author
from app.models.recipe import Recipe
from app.schemas.author import AuthorCreate, AuthorResponse, AuthorUpdate
from app.schemas.recipe import RecipeResponse

router = APIRouter(prefix="/authors", tags=["Authors"])

DBSession = Annotated[Session, Depends(get_db)]


@router.post("", response_model=AuthorResponse, status_code=status.HTTP_201_CREATED)
def create_author(data: AuthorCreate, db: DBSession):
    author = Author(name=data.name.strip(), email=str(data.email).strip())
    db.add(author)
    try:
        db.commit()
        db.refresh(author)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already in use")
    return author


@router.get("", response_model=list[AuthorResponse])
def list_authors(db: DBSession):
    return db.query(Author).all()


@router.get("/{author_id}", response_model=AuthorResponse)
def get_author(author_id: int, db: DBSession):
    author = db.get(Author, author_id)
    if author is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Author not found")
    return author


@router.put("/{author_id}", response_model=AuthorResponse)
def update_author(author_id: int, data: AuthorUpdate, db: DBSession):
    author = db.get(Author, author_id)
    if author is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Author not found")
    if data.name is not None:
        author.name = data.name.strip()
    if data.email is not None:
        author.email = str(data.email).strip()
    try:
        db.commit()
        db.refresh(author)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already in use")
    return author


@router.delete("/{author_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_author(author_id: int, db: DBSession):
    author = db.get(Author, author_id)
    if author is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Author not found")
    has_recipes = db.query(Recipe).filter(Recipe.author_id == author_id).first()
    if has_recipes:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Cannot delete author with existing recipes",
        )
    db.delete(author)
    db.commit()


@router.get("/{author_id}/recipes", response_model=list[RecipeResponse])
def get_author_recipes(author_id: int, db: DBSession):
    author = db.get(Author, author_id)
    if author is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Author not found")
    return db.query(Recipe).filter(Recipe.author_id == author_id).all()
