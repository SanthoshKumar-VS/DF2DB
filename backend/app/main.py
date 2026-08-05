from fastapi import FastAPI

from app.api.routes import router
from app.utils.logging_config import configure_logging

configure_logging()

app = FastAPI(
    title="ADF JSON to PySpark Generator POC",
    version="1.0.0",
    description="Backend-first POC to parse small ADF Pipeline JSON files and generate equivalent PySpark code.",
)

app.include_router(router)