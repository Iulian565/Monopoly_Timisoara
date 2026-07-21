from fastapi import Request, status
from fastapi.responses import JSONResponse


class AppException(Exception):
    def __init__(self, message: str, status_code: int) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class BadRequestError(AppException):
    def __init__(self, message: str = "Invalid request.") -> None:
        super().__init__(message, status.HTTP_400_BAD_REQUEST)


class UnauthorizedError(AppException):
    def __init__(self, message: str = "Authentication required.") -> None:
        super().__init__(message, status.HTTP_401_UNAUTHORIZED)


class NotFoundError(AppException):
    def __init__(self, message: str = "Resource not found.") -> None:
        super().__init__(message, status.HTTP_404_NOT_FOUND)


class ConflictError(AppException):
    def __init__(self, message: str = "Action conflicts with the current state.") -> None:
        super().__init__(message, status.HTTP_409_CONFLICT)


async def app_exception_handler(_: Request, exc: AppException) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message, "message": exc.message})
