from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
from fastapi.staticfiles import StaticFiles
import os

from api.app.core.config import settings, setup_logging
from api.app.api.v1.router import api_router
from api.app.utils import check_db_connection

from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from api.app.core.exceptions import http_exception_handler, validation_exception_handler, global_exception_handler


UPLOAD_DIR = "api/uploads"

# 1. Lifecycle Management
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    setup_logging()
    
    if not os.path.exists(UPLOAD_DIR):
        os.makedirs(UPLOAD_DIR)
        
    logger = logging.getLogger("uvicorn.error")
    
    logger.info(f"INFO:     Starting {settings.PROJECT_NAME}")
    logger.info("INFO:     Checking DB Connection...")
    
    # Retry logic blocks here until DB is ready
    await check_db_connection()
    
    logger.info("INFO:     DB Connected successfully.")
    yield
    # Shutdown
    logger.info(f"INFO:     Shutting down {settings.PROJECT_NAME}")

# 2. App Initialization
app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# Register Exception Handlers
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)

# 3. CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# static file
app.mount("/static", StaticFiles(directory=UPLOAD_DIR), name="static")

# 4. Router
app.include_router(api_router, prefix=settings.API_V1_STR)

# 5. Root
@app.get("/")
async def root():
    return {
        "message": f"Welcome to {settings.PROJECT_NAME}",
        "docs": "/docs",
        "health": f"{settings.API_V1_STR}/health"
    }