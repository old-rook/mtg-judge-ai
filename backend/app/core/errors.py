from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


def validation_error_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "The request did not satisfy the API schema.",
                "details": {"errors": exc.errors(include_input=False)},
                "request_id": getattr(request.state, "request_id", None),
            }
        },
    )
