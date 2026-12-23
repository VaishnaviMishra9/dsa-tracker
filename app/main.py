from fastapi import FastAPI, Depends, HTTPException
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


@app.get("/problems/{problem_id}", response_model=schemas.ProblemOut)
def get_problem(problem_id: int, db: Session = Depends(get_db)):
    problem = db.get(models.Problem, problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    return problem

@app.delete("/problems/{problem_id}", status_code=204)
def delete_problem(problem_id: int, db: Session = Depends(get_db)):
    problem = db.get(models.Problem, problem_id)
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    db.delete(problem)
    db.commit()