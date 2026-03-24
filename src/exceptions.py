"""Domain exceptions.

Services raise protocol-agnostic exceptions; controllers are responsible for
translating them into HTTP responses.
"""


class AppError(Exception):
    """Base class for all domain exceptions."""

    def __init__(self, detail: str) -> None:
        self.detail = detail
        super().__init__(detail)


class NotFoundError(AppError):
    """Raised when a requested resource does not exist."""


class ForbiddenError(AppError):
    """Raised when the current user lacks permission for an action."""


class ConflictError(AppError):
    """Raised when a business rule or uniqueness constraint is violated."""


class UnauthorizedError(AppError):
    """Raised when authentication credentials are invalid or missing."""
