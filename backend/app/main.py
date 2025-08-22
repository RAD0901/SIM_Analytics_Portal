"""
FastAPI Main Application
SIM Analytics Platform Backend
"""

import logging
import time
from contextlib import asynccontextmanager

from app.api.api_v1.api import api_router
from app.core.config import get_settings
from app.core.exceptions import SIMAnalyticsException
from app.core.logging import setup_logging
from app.database.connection import health_check, test_connection
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events"""
    # Startup
    logger.info("Starting SIM Analytics Platform API...")

    # Test database connection
    try:
        if not test_connection():
            logger.error("Database connection failed!")
            raise Exception("Cannot start application - database unavailable")

        logger.info("Database connection successful")
        logger.info(
            f"API started successfully on {settings.API_HOST}:{settings.API_PORT}"
        )
    except Exception as e:
        logger.warning(f"Database connection test failed: {e}. Continuing startup...")

    yield

    # Shutdown
    logger.info("Shutting down SIM Analytics Platform API...")


# Create FastAPI application
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="SIM Analytics Platform for Sabre Radio Networks - Analyze and reconcile SIM card data between network providers and TechTool system",
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json" if settings.DEBUG else None,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    lifespan=lifespan,
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Trusted Host Middleware
if settings.TRUSTED_HOSTS:
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.TRUSTED_HOSTS)


# Request timing middleware
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)

    # Log slow requests
    if process_time > 1.0:
        logger.warning(
            f"Slow request: {request.method} {request.url} took {process_time:.2f}s"
        )

    return response


# Exception Handlers
@app.exception_handler(SIMAnalyticsException)
async def sim_analytics_exception_handler(request: Request, exc: SIMAnalyticsException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.__class__.__name__,
            "message": exc.message,
            "details": exc.details,
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # Convert errors to ensure JSON serialization
    errors = []
    for error in exc.errors():
        serializable_error = {}
        for key, value in error.items():
            if isinstance(value, bytes):
                serializable_error[key] = value.decode("utf-8", errors="replace")
            else:
                serializable_error[key] = value
        errors.append(serializable_error)

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "VALIDATION_ERROR",
            "message": "Request validation failed",
            "details": errors,
        },
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": "HTTP_ERROR", "message": exc.detail, "details": None},
    )


# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)


# Health check endpoint
@app.get("/health")
async def health():
    """Health check endpoint"""
    db_health = health_check()

    return {
        "status": "healthy" if db_health["status"] == "healthy" else "unhealthy",
        "timestamp": time.time(),
        "version": settings.VERSION,
        "database": db_health,
    }


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "SIM Analytics Platform API",
        "version": settings.VERSION,
        "docs": "/docs" if settings.DEBUG else "Documentation disabled in production",
    }
