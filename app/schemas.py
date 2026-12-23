from datetime import date
from pydantic import BaseModel, ConfigDict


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