from pydantic import BaseModel


class IngredientCreate(BaseModel):
    name: str


class IngredientUpdate(BaseModel):
    name: str | None = None


class IngredientResponse(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}
