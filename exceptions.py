from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class CerbereAgentError(Exception):
    status_code: int = 500
    error_code: str = "internal_error"

    def __init__(self, detail: str) -> None:
        self.detail = detail
        super().__init__(detail)


class DocumentNotFoundError(CerbereAgentError):
    status_code = 404
    error_code = "document_not_found"

    def __init__(self, document_id: str) -> None:
        super().__init__(f"Document '{document_id}' not found.")


class DocumentIngestError(CerbereAgentError):
    status_code = 422
    error_code = "document_ingest_failed"


class UnsupportedFileTypeError(CerbereAgentError):
    status_code = 415
    error_code = "unsupported_file_type"

    def __init__(self, content_type: str) -> None:
        super().__init__(f"File type '{content_type}' is not supported. Use PDF or plain text.")


class FileTooLargeError(CerbereAgentError):
    status_code = 413
    error_code = "file_too_large"

    def __init__(self, max_mb: int) -> None:
        super().__init__(f"File exceeds the {max_mb} MB limit.")


class AgentError(CerbereAgentError):
    status_code = 500
    error_code = "agent_error"


class CerbereAPIError(CerbereAgentError):
    status_code = 502
    error_code = "upstream_error"


async def cerbere_agent_exception_handler(request: Request, exc: CerbereAgentError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.error_code, "detail": exc.detail},
    )


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(CerbereAgentError, cerbere_agent_exception_handler)
