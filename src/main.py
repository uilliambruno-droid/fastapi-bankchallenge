from contextlib import asynccontextmanager

from fastapi import FastAPI

import src.controllers.auth as auth_controller
import src.controllers.transaction as transaction_controller
import src.models.account  # noqa: F401
import src.models.transaction  # noqa: F401
from src.config import settings
from src.database import database
from src.middleware import (
    RequestLoggerMiddleware,
    SecurityHeadersMiddleware,
    setup_cors,
)
from src.observability import configure_logging, setup_exception_handlers

configure_logging()


@asynccontextmanager
async def lifespan(_: FastAPI):
    await database.connect()
    yield
    await database.disconnect()


app = FastAPI(
    title="FastAPI Bank Challenge",
    summary="Bank account API with JWT authentication and statements",
    description=(
        "Asynchronous banking API with JWT authentication, transaction registration, "
        "and account statement retrieval."
    ),
    version="1.0.0",
    lifespan=lifespan,
    contact={"name": "Uilliam Bruno", "email": "uilliambruno@gmail.com"},
    servers=[{"url": "http://localhost:8000", "description": "Development server"}],
)

setup_cors(app)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RequestLoggerMiddleware)
setup_exception_handlers(app)

app.include_router(auth_controller.router, tags=["Authentication"])
app.include_router(transaction_controller.router, tags=["Transactions"])


@app.get("/", tags=["Health"], summary="API health check")
async def root() -> dict[str, str]:
    return {
        "message": "FastAPI Bank Challenge is online.",
        "environment": settings.app_env,
    }
