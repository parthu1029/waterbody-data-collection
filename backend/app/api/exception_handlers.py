from fastapi import Request
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    ValidationError,
    NotFoundError,
    DatabaseError,
)

def _error_response(status_code: int, message: str):
    return JSONResponse(
        status_code=status_code,
        content={
            "success": False,
            "error": {
                "message": message
            },
        },
    )

def validation_exception_handler(request, exc):
    return _error_response(400, str(exc))


def not_found_exception_handler(request, exc):
    return _error_response(404, str(exc))


def database_exception_handler(request, exc):
    return _error_response(500, "Database error occurred")


def generic_exception_handler(request, exc):
    return _error_response(500, "Internal server error")

