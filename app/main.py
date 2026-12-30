from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from datetime import date, timedelta

from . import models, schemas, security, scheduler

from . import models, schemas, security
from .database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="DSA Tracker")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> models.User:
    user_id = security.decode_access_token(token)
    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user = db.get(models.User, user_id)
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def get_user_problem_or_404(
    db: Session, problem_id: int, user_id: int
) -> models.Problem:
    problem = (
        db.query(models.Problem)
        .filter(models.Problem.id == problem_id, models.Problem.user_id == user_id)
        .first()
    )
    if not problem:
        raise HTTPException(status_code=404, detail="Problem not found")
    return problem


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/signup", response_model=schemas.UserOut, status_code=201)
def signup(data: schemas.UserCreate, db: Session = Depends(get_db)):
    email = data.email.lower()

    existing = db.query(models.User).filter(models.User.email == email).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    user = models.User(
        email=email,
        hashed_password=security.hash_password(data.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/login", response_model=schemas.Token)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = (
        db.query(models.User)
        .filter(models.User.email == form.username.lower())
        .first()
    )
    if not user or not security.verify_password(form.password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = security.create_access_token(user.id)
    return {"access_token": token, "token_type": "bearer"}


@app.get("/me", response_model=schemas.UserOut)
def read_me(current_user: models.User = Depends(get_current_user)):
    return current_user


@app.post("/problems", response_model=schemas.ProblemOut, status_code=201)
def create_problem(
    data: schemas.ProblemCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    problem = models.Problem(
    **data.model_dump(),
    user_id=current_user.id,
    next_review=date.today() + timedelta(days=scheduler.interval_for(0)),
)
    db.add(problem)
    db.commit()
    db.refresh(problem)
    return problem


@app.get("/problems", response_model=list[schemas.ProblemOut])
def list_problems(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return (
        db.query(models.Problem)
        .filter(models.Problem.user_id == current_user.id)
        .order_by(models.Problem.id)
        .all()
    )
@app.get("/problems/today", response_model=list[schemas.ProblemOut])
def problems_due_today(
    as_of: date | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    check_date = as_of or date.today()
    return (
        db.query(models.Problem)
        .filter(
            models.Problem.user_id == current_user.id,
            models.Problem.next_review <= check_date,
        )
        .order_by(models.Problem.next_review, models.Problem.id)
        .all()
    )

@app.get("/problems/{problem_id}", response_model=schemas.ProblemOut)
def get_problem(
    problem_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    return get_user_problem_or_404(db, problem_id, current_user.id)


@app.delete("/problems/{problem_id}", status_code=204)
def delete_problem(
    problem_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    problem = get_user_problem_or_404(db, problem_id, current_user.id)
    db.delete(problem)
    db.commit()
@app.post("/problems/{problem_id}/review", response_model=schemas.ProblemOut)
def review_problem(
    problem_id: int,
    data: schemas.ReviewRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    problem = get_user_problem_or_404(db, problem_id, current_user.id)
    problem.review_count, problem.next_review = scheduler.calculate_next_review(
        problem.review_count, data.result
    )
    db.commit()
    db.refresh(problem)
    return problem