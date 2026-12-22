from fastapi import FastAPI
from . import models
from .database import engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="DSA Tracker")

@app.get("/health")
def health():
    return {"status": "ok"}
@app.get("/hello/{name}")
def hello(name: str):
    return {"message": f"Hello {name}"}

@app.get("/search")
def search(topic: str, limit: int = 10):
    return {"topic": topic, "limit": limit}