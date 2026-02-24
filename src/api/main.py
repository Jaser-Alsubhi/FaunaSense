import time

from fastapi import FastAPI
from sqlalchemy.exc import OperationalError

from .routes import reports
from .database import engine
from .models import Base


app = FastAPI(title="Wildlife Decision Support api")


@app.on_event("startup")
def on_startup():
    # Bootstrap only. Once Alembic is added, remove this and use migrations.
    # Retry because MySQL might not be ready the moment the container starts.
    last_error: Exception | None = None

    for attempt in range(1, 31):  # 30 attempts * 2s = ~60s max wait
        try:
            Base.metadata.create_all(bind=engine)
            return
        except OperationalError as e:
            last_error = e
            time.sleep(2)

    raise RuntimeError(f"Database not ready after retries. Last error: {last_error}")


@app.get("/")
def root():
    return {"message": "WildKind API is running. Visit /docs"}


@app.get("/health")
def health():
    return {"status": "ok"}


app.include_router(reports.router)