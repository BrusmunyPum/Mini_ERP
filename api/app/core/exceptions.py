from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from api.app.schemas.response import StandardResponse
import logging

logger = logging.getLogger(__name__)

async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """
    Captures generic HTTPExceptions (404, 403, etc.) and formats them.
    """
    return JSONResponse(
        status_code=exc.status_code,
        content=StandardResponse(
            success=False,
            message=str(exc.detail),
            error_code=f"HTTP_{exc.status_code}"
        ).model_dump()
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Captures Pydantic validation errors (422) and simplifies the output.
    """
    errors = []
    for error in exc.errors():
        field = ".".join(str(x) for x in error["loc"])
        msg = error["msg"]
        errors.append(f"{field}: {msg}")
    
    error_message = " | ".join(errors)
    logger.warning(f"Validation Error: {error_message}")

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=StandardResponse(
            success=False,
            message="Validation Failed",
            data={"details": errors},
            error_code="VALIDATION_ERROR"
        ).model_dump()
    )

async def global_exception_handler(request: Request, exc: Exception):
    """
    Catch-all for unexpected 500 errors.
    """
    logger.error(f"Global Exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=StandardResponse(
            success=False,
            message="Internal Server Error",
            error_code="SERVER_ERROR"
        ).model_dump()
    )