import os
import time

import sentry_sdk
from fastapi import FastAPI
from sqlalchemy.exc import OperationalError
from sentry_sdk.integrations.fastapi import FastApiIntegration
from sentry_sdk.integrations.starlette import StarletteIntegration

from .routes import reports
from .database import engine
from .models import Base


sentry_dsn = os.getenv("SENTRY_DSN")
sentry_environment = os.getenv("SENTRY_ENVIRONMENT", "development")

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

app = FastAPI(title="Wildlife Decision Support api")


@app.on_event("startup")
def on_startup():
    last_error: Exception | None = None

    for attempt in range(1, 31):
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


if sentry_environment == "development":
    @app.get("/sentry-debug")
    def trigger_error():
        raise RuntimeError("Sentry test error from FaunaSense")


app.include_router(reports.router)