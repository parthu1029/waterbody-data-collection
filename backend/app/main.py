from fastapi import FastAPI
from app.core.config import settings
from app.core.logging import setup_logging
from app.api.health import router as health_router
from app.core.database import init_db

from app.api.router import api_router

from app.core.exceptions import (
    ValidationError,
    NotFoundError,
    DatabaseError,
)

from app.api.exception_handlers import (
    validation_exception_handler,
    not_found_exception_handler,
    database_exception_handler,
    generic_exception_handler,
)

from fastapi.middleware.gzip import GZipMiddleware

from fastapi.middleware.cors import CORSMiddleware

setup_logging()

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    if settings.env == "development":
        init_db()

app.include_router(health_router)
app.include_router(api_router)


@app.get("/")
def root():
    return {"message": "Backend is running"}

app.add_exception_handler(
    ValidationError,
    validation_exception_handler,
)

app.add_exception_handler(
    NotFoundError,
    not_found_exception_handler,
)

app.add_exception_handler(
    DatabaseError,
    database_exception_handler,
)

app.add_exception_handler(
    Exception,
    generic_exception_handler,
)

app.add_middleware(
    GZipMiddleware,
    minimum_size=1000,
)