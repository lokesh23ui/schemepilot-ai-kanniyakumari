from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.api import auth, compliance, dashboard_admin, projects, roadmaps, schemes
from app.core.config import get_settings
from app.db.seed import seed_database
from app.db.session import Base, SessionLocal, engine
from app.models import *  # noqa: F401, F403

settings = get_settings()
limiter = Limiter(key_func=get_remote_address, default_limits=["120/minute"])


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "SchemePilot AI (KKH-26) — Government Schemes Planning & Decision Support System. "
        "From Development Intent to Verified Government Funding."
    ),
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept", "Origin", "X-Requested-With"],
    max_age=600,
)


@app.get("/health", tags=["Health"])
def health_check():
    db = SessionLocal()
    try:
        db.execute(text("SELECT 1"))
        db_status = "connected"
    except SQLAlchemyError:
        return JSONResponse(
            status_code=503,
            content={
                "status": "degraded",
                "service": settings.APP_NAME,
                "version": settings.APP_VERSION,
                "environment": settings.APP_ENV,
                "database_status": "disconnected",
                "detail": "Database connectivity failure",
            },
        )
    finally:
        db.close()

    return {
        "status": "ok",
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
        "demo_mode": settings.DEMO_MODE,
        "ai_mode": "gemini_live" if settings.ai_live_enabled else "deterministic_demo",
        "database_dialect": engine.dialect.name,
        "database_status": db_status,
    }


@app.get("/", tags=["Health"])
def root():
    return {
        "name": settings.APP_NAME,
        "tagline": "From Development Intent to Verified Government Funding.",
        "docs_url": "/docs",
        "health_url": "/health",
    }


@app.exception_handler(SQLAlchemyError)
async def database_exception_handler(_request: Request, _exc: SQLAlchemyError):
    return JSONResponse(
        status_code=503,
        content={"detail": "Database connectivity failure. Please verify database configuration and retry."},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(_request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error": str(exc) if not settings.is_production else "Unexpected server error",
        },
    )


app.include_router(auth.router)
app.include_router(schemes.router)
app.include_router(projects.router)
app.include_router(compliance.router)
app.include_router(roadmaps.router)
app.include_router(dashboard_admin.router)
