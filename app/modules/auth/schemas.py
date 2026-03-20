from pydantic import BaseModel, ConfigDict, EmailStr


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str | None = None


class UserBase(BaseModel):
    email: EmailStr
    is_active: bool = True


class UserRead(UserBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
