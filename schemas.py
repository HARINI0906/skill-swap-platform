from pydantic import BaseModel


# ---------------- USER SCHEMAS ----------------
class UserCreate(BaseModel):
    name: str
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: str

    class Config:
        from_attributes = True


# ---------------- SKILL SCHEMAS ----------------
class SkillCreate(BaseModel):
    name: str
    type: str
    user_id: int


class SkillResponse(BaseModel):
    id: int
    name: str
    type: str
    user_id: int

    class Config:
        from_attributes = True

class LoginRequest(BaseModel):
    email: str
    password: str