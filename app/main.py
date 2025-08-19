from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
import logging
from .config import settings
from .routes import upload, static_files,process

# Setup logging
logging.basicConfig(
    level=logging.DEBUG if settings.debug else logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Youtube Automation",
    description="A FastAPI server with file upload and static file serving",
    version="1.0.0",
    debug=settings.debug
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.debug else ["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create necessary directories
os.makedirs("static/uploads", exist_ok=True)
os.makedirs("static/html", exist_ok=True)
os.makedirs("static/css", exist_ok=True)
os.makedirs("static/js", exist_ok=True)
os.makedirs("static/img", exist_ok=True)
os.makedirs("static/audio", exist_ok=True)
os.makedirs("static/workspace", exist_ok=True)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Include routers
app.include_router(upload.router, prefix="/api/v1")
app.include_router(static_files.router, prefix="/api/v1")
app.include_router(process.router, prefix="/api/v1")

@app.get("/")
async def root():
    return {
        "message": "FastAPI Server is running",
        "environment": settings.environment,
        "debug": settings.debug
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "environment": settings.environment}

# Exception handlers
@app.exception_handler(413)
async def request_entity_too_large(request: Request, exc):
    return JSONResponse(
        status_code=413,
        content={"error": "File too large"}
    )
