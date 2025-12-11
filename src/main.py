import time
import uuid

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from .logger import REQUEST_ID_CTX, logger


app = FastAPI(title="Python/FastAPI Logging")


@app.middleware("http")
async def add_request_id(request: Request, call_next):
    req_id = request.headers.get("X-REQUEST-ID") or str(uuid.uuid4())
    REQUEST_ID_CTX.set(req_id)

    start = time.perf_counter()

    response = await call_next(request)
    
    duration_ms = (time.perf_counter() - start) * 1000

    logger.info(
        "HTTP Request",
        extra={
            "request_id": req_id,
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "duration_ms": duration_ms,
        }
    )
    response.headers["X-REQUEST-ID"] = req_id
    return response


@app.get("/logs", status_code=status.HTTP_200_OK)
def logging():
    logger.info("This is a test info line", extra={"foo": "bar"})
    logger.critical("testing err", extra={"foo": "bar"})
    logger.warning("This is a test warning line", extra={"foo": "bar"})


    raise Exception("Could not connect the the database, check credentials")


@app.get("/", status_code=status.HTTP_200_OK)
def root():
    return {
        "message": "Welcome to Python Logging",
        "logs": "Visit /logs to see logging in action",
    }

@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, e: Exception):
    logger.critical("Unhandled exception", exc_info=True, extra={
        "exception": e,
    })
    return JSONResponse(
        content={"message": "Something went wrong. Please check the logs"},
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
