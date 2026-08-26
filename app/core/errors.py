"""Application error hierarchy and the handlers that translate it to HTTP.

Services and repositories raise these domain errors instead of framework
exceptions; :func:`register_error_handlers` maps them onto JSON responses (or
HTML, for browser navigation) at the edge.
"""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


class AppError(Exception):
    """Base class for expected, client-facing application errors."""

    status_code: int = 400
    code: str = "app_error"
    message: str = "The request could not be completed."

    def __init__(self, message: str | None = None, *, code: str | None = None):
        self.message = message or self.message
        self.code = code or self.code
        super().__init__(self.message)

    def to_dict(self) -> dict:
        return {"error": {"code": self.code, "message": self.message}}


class NotFoundError(AppError):
    status_code = 404
    code = "not_found"
    message = "The requested resource was not found."


class ValidationError(AppError):
    status_code = 422
    code = "validation_error"
    message = "The submitted data was invalid."


class AuthenticationError(AppError):
    status_code = 401
    code = "authentication_error"
    message = "Authentication is required."


class PermissionError(AppError):
    status_code = 403
    code = "permission_denied"
    message = "You do not have permission to perform this action."


class ConflictError(AppError):
    status_code = 409
    code = "conflict"
    message = "The request conflicts with the current state."


def register_error_handlers(app: FastAPI) -> None:
    """Attach the JSON handler for :class:`AppError` to ``app``."""

    @app.exception_handler(AppError)
    async def _handle_app_error(_: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content=exc.to_dict())

    @app.exception_handler(StarletteHTTPException)
    async def _handle_http_exception(request: Request, exc: StarletteHTTPException):
        # API and static paths always get JSON; browser navigation to an unknown
        # page gets the friendly HTML not-found screen.
        path = request.url.path
        is_browser_page = not (path.startswith("/api") or path.startswith("/static"))
        if exc.status_code == 404 and is_browser_page:
            # Imported lazily to avoid a core -> web import at module load.
            from app.web.templating import render

            return render(
                request,
                "not_found.html",
                {"current_user": None, "message": "This page could not be found."},
                status_code=404,
            )
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": "http_error", "message": exc.detail}},
        )
