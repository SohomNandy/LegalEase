import time
import uuid
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import STATIC_DIR
from app.routers import (
    datasets,
    health,
    ingest,
    languages,
    metadata,
    models,
    pipeline,
    search_verify,
    setup,
    voice,
)
from app.verify.records import init_db

# Initialize FastAPI application
app = FastAPI(
    title="LegalEase - Multilingual Indian Legal Assistant",
    version="1.4.0",
    description="Zero-hallucination multilingual legal assistant for Indian Law.",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_request_id_and_audit(request: Request, call_next):
    req_id = request.headers.get("X-Request-ID") or f"req_{uuid.uuid4().hex[:12]}"
    response = await call_next(request)
    response.headers["X-Request-ID"] = req_id
    return response


@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):
    # Ensure uniform error response contract: {"error": {"code": "...", "message": "..."}}
    if isinstance(exc.detail, dict) and "code" in exc.detail:
        err_body = exc.detail
    else:
        code = "BAD_REQUEST" if exc.status_code == 400 else "UNPROCESSABLE_ENTITY" if exc.status_code == 422 else "ERROR"
        err_body = {"code": code, "message": str(exc.detail)}

    headers = getattr(exc, "headers", None) or {}
    req_id = request.headers.get("X-Request-ID") or f"req_{uuid.uuid4().hex[:12]}"
    headers["X-Request-ID"] = req_id
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": err_body},
        headers=headers,
    )


# Serve Static Assets
STATIC_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


# Main Screen (#48)
@app.get("/", response_class=FileResponse)
def get_main_screen():
    index_html = STATIC_DIR / "index.html"
    return FileResponse(str(index_html), media_type="text/html")


# Wire Routers
app.include_router(health.router)
app.include_router(models.router)
app.include_router(datasets.router)
app.include_router(ingest.router)
app.include_router(languages.router)
app.include_router(search_verify.router)
app.include_router(pipeline.router)
app.include_router(voice.router)
app.include_router(metadata.router)
app.include_router(setup.router)


@app.on_event("startup")
def on_startup():
    # Lazy, fast startup: initialize SQLite record store
    init_db()
