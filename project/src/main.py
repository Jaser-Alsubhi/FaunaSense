import os
import time
from pathlib import Path

import sentry_sdk
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from prometheus_fastapi_instrumentator import Instrumentator
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.starlette import StarletteIntegration
from sqlalchemy.exc import OperationalError

from project.src.api.routes import auth, map, reports
from project.src.database import engine
from project.src.models import Base

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DIR = PROJECT_ROOT / "frontend"
DATA_DIR = PROJECT_ROOT.parent / "data"

app_env = os.getenv("APP_ENV", "development").strip().lower()
sentry_dsn = os.getenv("SENTRY_DSN", "").strip()
sentry_environment = os.getenv("SENTRY_ENVIRONMENT", app_env).strip().lower()

if sentry_dsn:
    sentry_sdk.init(
        dsn=sentry_dsn,
        environment=sentry_environment,
        integrations=[
            StarletteIntegration(transaction_style="endpoint"),
            FastApiIntegration(transaction_style="endpoint"),
        ],
        traces_sample_rate=1.0,
        send_default_pii=False,
    )

app = FastAPI(title="Wildlife Decision Support API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:8000",
        "http://localhost:8000",
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:63342",
        "http://localhost:63342",
        "null",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Instrumentator().instrument(app).expose(app, endpoint="/metrics")


@app.on_event("startup")
def on_startup():
    last_error: Exception | None = None

    for _attempt in range(1, 31):
        try:
            Base.metadata.create_all(bind=engine)
            return
        except OperationalError as error:
            last_error = error
            time.sleep(2)

    raise RuntimeError(f"Database not ready after retries. Last error: {last_error}")


@app.get("/")
def serve_landing_page():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


if app_env == "development":

    @app.get("/sentry-debug")
    def trigger_error():
        raise RuntimeError("Sentry test error from FaunaSense")


app.include_router(reports.router)
app.include_router(auth.router)
app.include_router(map.router)

if DATA_DIR.exists():
    app.mount(
        "/data",
        StaticFiles(directory=str(DATA_DIR)),
        name="data",
    )

app.mount(
    "/",
    StaticFiles(directory=str(FRONTEND_DIR), html=True),
    name="frontend",
)