from fastapi import FastAPI
from .routes import reports


app = FastAPI(title="Wildlife Decision Support api")

@app.get("/")
def root():
    return {"message": "WildKind API is running. Visit /docs"}

@app.get("/health")
def health():
    return {"status": "ok"}

app.include_router(reports.router)