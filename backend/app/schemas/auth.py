from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    full_name: str = Field(min_length=2)
    employee_id: str | None = None
    department: str | None = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserResponse"


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    employee_id: str | None
    department: str | None
    role: str
    preferred_language: str

    class Config:
        from_attributes = True


class LanguageUpdate(BaseModel):
    language: str = Field(pattern="^(en|hi)$")
