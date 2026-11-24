from fastapi import FastAPI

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
