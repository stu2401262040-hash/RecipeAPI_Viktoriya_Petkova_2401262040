from pydantic import BaseModel, ConfigDict


class IngredientCreate(BaseModel):
    name: str


class IngredientUpdate(BaseModel):
    name: str | None = None


class IngredientResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
