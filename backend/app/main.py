"""
app/main.py — FastAPI application entry point.

Configures:
- CORS
- Rate limiting
- Security headers
- Database initialization
- All routers
- Health check
- Error handlers
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.config import get_settings
from app.core.rate_limiter import limiter
from app.database import init_db
from app.routers import auth, children, dashboard, lessons, ocr, practice, rewards, tts, translation, vocabulary
from app.utils.logger import logger, setup_logger

settings = get_settings()


# ── Lifespan: startup + shutdown ──────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize resources on startup, clean up on shutdown."""
    setup_logger()
    logger.info(f"Starting {settings.app_name} (env={settings.app_env})")

    # Initialize database tables
    await init_db()
    logger.info("Database initialized")

    # Pre-warm Whisper model in background (non-blocking)
    import asyncio
    asyncio.create_task(_warm_models())

    yield

    logger.info("Shutting down...")


async def _warm_models():
    """Pre-load AI models in the background after startup."""
    try:
        import asyncio
        await asyncio.sleep(2)  # Give server time to start

        # NLLB translation model (Telugu/Gujarati support) — starts the
        # one-time ~600 MB download in its own daemon thread.
        from app.services import nllb_service
        nllb_service.warmup_in_background()

        logger.info("Pre-warming Whisper model...")
        from app.services.whisper_service import _load_model
        import concurrent.futures
        loop = asyncio.get_event_loop()
        with concurrent.futures.ThreadPoolExecutor() as pool:
            await loop.run_in_executor(pool, _load_model)
        logger.info("Whisper model ready")
    except Exception as e:
        logger.warning(f"Model pre-warming failed (will load on first request): {e}")


# ── App instance ──────────────────────────────────────────────
app = FastAPI(
    title=settings.app_name,
    description="AI-powered multilingual reading tutor for children",
    version="1.0.0",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    lifespan=lifespan,
)

# ── Rate limiter ───────────────────────────────────────────────
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

# ── CORS ───────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── GZip compression ──────────────────────────────────────────
app.add_middleware(GZipMiddleware, minimum_size=1000)


# ── Security headers middleware ────────────────────────────────
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """Add security headers to all responses."""
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


# ── Global error handler ───────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch-all error handler to avoid leaking stack traces."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An internal server error occurred. Please try again."},
    )


# ── Routers ───────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(children.router)
app.include_router(ocr.router)
app.include_router(tts.router)
app.include_router(translation.router)
app.include_router(practice.router)
app.include_router(lessons.router)
app.include_router(vocabulary.router)
app.include_router(dashboard.router)
app.include_router(rewards.router)


# ── Health check ───────────────────────────────────────────────
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint for Docker."""
    return {
        "status": "healthy",
        "app": settings.app_name,
        "env": settings.app_env,
    }


@app.get("/", tags=["Root"])
async def root():
    return {"message": f"Welcome to {settings.app_name} API", "docs": "/docs"}
