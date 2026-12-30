from datetime import date
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from typing import Literal


class ProblemCreate(BaseModel):
    title: str
    link: str | None = None
    topic: str
    difficulty: str
    notes: str | None = None


class ProblemOut(ProblemCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    solved_on: date
    next_review: date
    review_count: int
class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr

class Token(BaseModel):
    access_token: str
    token_type: str
class ReviewRequest(BaseModel):
    result: Literal["forgot", "hard", "good"]