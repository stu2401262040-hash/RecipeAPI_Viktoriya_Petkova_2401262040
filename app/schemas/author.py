from pydantic import BaseModel, EmailStr, ConfigDict


class AuthorCreate(BaseModel):
    name: str
    email: EmailStr


class AuthorUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None


class AuthorResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
