import json
import logging
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.exceptions import (
    AppError,
    ConflictError,
    ForbiddenError,
    NotFoundError,
    UnauthorizedError,
)


def configure_logging() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s")


def log_event(
    logger: logging.Logger,
    level: int,
    event: str,
    **context: Any,
) -> None:
    payload = {"event": event, **context}
    logger.log(level, json.dumps(payload, default=str, ensure_ascii=False))


def setup_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def handle_domain_error(request: Request, exc: AppError) -> JSONResponse:
        status_code = status.HTTP_400_BAD_REQUEST
        if isinstance(exc, NotFoundError):
            status_code = status.HTTP_404_NOT_FOUND
        elif isinstance(exc, ConflictError):
            status_code = status.HTTP_409_CONFLICT
        elif isinstance(exc, ForbiddenError):
            status_code = status.HTTP_403_FORBIDDEN
        elif isinstance(exc, UnauthorizedError):
            status_code = status.HTTP_401_UNAUTHORIZED

        log_event(
            logging.getLogger(__name__),
            logging.WARNING,
            "domain_exception",
            request_id=getattr(request.state, "request_id", None),
            path=request.url.path,
            method=request.method,
            status_code=status_code,
            error_type=type(exc).__name__,
            detail=exc.detail,
        )
        return JSONResponse(status_code=status_code, content={"detail": exc.detail})

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(
        request: Request,
        exc: RequestValidationError,
    ) -> JSONResponse:
        log_event(
            logging.getLogger(__name__),
            logging.INFO,
            "validation_error",
            request_id=getattr(request.state, "request_id", None),
            path=request.url.path,
            method=request.method,
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            errors=exc.errors(),
        )
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={"detail": jsonable_encoder(exc.errors())},
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        request_id = getattr(request.state, "request_id", None)
        log_event(
            logging.getLogger(__name__),
            logging.ERROR,
            "unhandled_exception",
            request_id=request_id,
            path=request.url.path,
            method=request.method,
            error_type=type(exc).__name__,
            error_message=str(exc),
        )
        detail = "Internal server error"
        if request_id is not None:
            detail = f"Internal server error (request_id={request_id})"

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": detail},
        )
