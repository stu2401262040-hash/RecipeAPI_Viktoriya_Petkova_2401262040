from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.exceptions import AppError, ConflictError, DuplicationError, NotFound
from app.routers import authors, categories, ingredients, recipes

app = FastAPI(
    title="Recipe Catalog API",
    description="REST API for managing recipes, authors, categories, and ingredients.",
    version="1.0.0",
)

app.include_router(authors.router)
app.include_router(categories.router)
app.include_router(ingredients.router)
app.include_router(recipes.router)


@app.exception_handler(AppError)
def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
    if type(exc) is NotFound:
        status_code = status.HTTP_404_NOT_FOUND
    elif type(exc) is DuplicationError:
        status_code = status.HTTP_409_CONFLICT
    elif type(exc) is ConflictError:
        status_code = status.HTTP_409_CONFLICT
    else:
        status_code = status.HTTP_400_BAD_REQUEST
    return JSONResponse(status_code=status_code, content={"error_message": exc.message})
