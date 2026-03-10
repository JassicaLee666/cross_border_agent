# app/main.py
"""
Cross-Border E-Commerce Intelligent Agent — FastAPI Application
"""
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from loguru import logger

from app.config import settings
from app.database import init_db, close_db
from app.api.v1 import v1_router
from app.utils.logger import setup_logger

setup_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown lifecycle."""
    logger.info(f"🚀 Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    await init_db()
    logger.info("✅ Database initialized")
    yield
    logger.info("🛑 Shutting down...")
    await close_db()
    logger.info("✅ Connections closed")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
## Cross-Border E-Commerce Intelligent Agent API

An AI-powered platform for cross-border e-commerce sellers.

### Core Modules:
- 🛍️ **Product Selection** — Market analysis, competitor intelligence, profit calculation
- 📝 **Listing Optimization** — GPT-4 powered multilingual listing generation
- 📈 **Sales Prediction** — Prophet/ARIMA time-series forecasting
- 💡 **Advertising** — PID-based bid optimization, A/B testing
- ⭐ **Review Management** — Sentiment analysis, auto-reply generation
- 📦 **Inventory** — Stockout prediction, safety stock, ABC analysis
- 🚢 **Supply Chain** — Supplier evaluation, logistics cost comparison
- 📊 **BI Dashboard** — Real-time metrics and WebSocket updates
- 🤖 **AI Agent** — Natural language interface to all capabilities
    """,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# ─── Middleware ───────────────────────────────────────────────────────────────
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def request_timing_middleware(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = round((time.time() - start) * 1000, 2)
    response.headers["X-Process-Time-Ms"] = str(duration)
    if duration > 5000:
        logger.warning(f"Slow request: {request.method} {request.url.path} took {duration}ms")
    return response

# ─── Global Exception Handler ────────────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception on {request.url}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"success": False, "error": "Internal server error", "detail": str(exc)},
    )

# ─── Include API Router ──────────────────────────────────────────────────────
app.include_router(v1_router)

# ─── Health Check ────────────────────────────────────────────────────────────
@app.get("/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }

@app.get("/", tags=["Root"])
async def root():
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/docs",
    }
