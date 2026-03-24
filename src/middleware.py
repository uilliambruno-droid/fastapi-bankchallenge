"""Application middleware for logging, tracing, and security."""

import logging
import time
import uuid
from collections.abc import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.cors import CORSMiddleware

from src.config import settings
from src.observability import log_event

logger = logging.getLogger(__name__)


class RequestLoggerMiddleware(BaseHTTPMiddleware):
    """Logs requests and responses with timing and request IDs."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id

        method = request.method
        path = request.url.path
        query_string = request.url.query
        client_host = request.client.host if request.client else "unknown"

        log_event(
            logger,
            logging.INFO,
            "request_started",
            request_id=request_id,
            method=method,
            path=path,
            query_string=query_string,
            client=client_host,
        )

        start_time = time.perf_counter()
        try:
            response = await call_next(request)
            elapsed_seconds = time.perf_counter() - start_time
            log_event(
                logger,
                logging.INFO,
                "request_completed",
                request_id=request_id,
                method=method,
                path=path,
                status_code=response.status_code,
                elapsed_seconds=elapsed_seconds,
            )
            response.headers["X-Request-ID"] = request_id
            return response
        except Exception as exc:
            elapsed_seconds = time.perf_counter() - start_time
            log_event(
                logger,
                logging.ERROR,
                "request_failed",
                request_id=request_id,
                method=method,
                path=path,
                elapsed_seconds=elapsed_seconds,
                error_type=type(exc).__name__,
                error_message=str(exc),
            )
            raise


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Adds security headers to every response."""

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = (
            "geolocation=(), microphone=(), camera=()"
        )
        return response


def setup_cors(app) -> None:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID"],
        max_age=3600,
    )
