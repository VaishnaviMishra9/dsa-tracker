from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from . import models, schemas
from .database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="DSA Tracker")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/problems", response_model=schemas.ProblemOut, status_code=201)
def create_problem(data: schemas.ProblemCreate, db: Session = Depends(get_db)):
    problem = models.Problem(**data.model_dump())
    db.add(problem)
    db.commit()
    db.refresh(problem)
    return problem


@app.get("/problems", response_model=list[schemas.ProblemOut])
def list_problems(db: Session = Depends(get_db)):
    return db.query(models.Problem).all()