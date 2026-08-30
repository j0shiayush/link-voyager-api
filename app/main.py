import os
import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from app.api.endpoints import router as profile_router
from app.config import settings

app = FastAPI(
    title="LinkVoyager API",
    description="A reverse-engineered, high-performance API that extracts structured LinkedIn profile data.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = f"{process_time:.3f}s"
    return response

app.include_router(profile_router)

@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def serve_frontend():
    # Fallback absolute path resolution for reading the index.html
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    index_path = os.path.join(base_dir, "public", "index.html")
    
    try:
        with open(index_path, "r", encoding="utf-8") as f:
            html_content = f.read()
        return HTMLResponse(content=html_content, status_code=200)
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Frontend UI missing. Proceed to <a href='/docs'>/docs</a> for the API.</h1>", status_code=404)

@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "credentials_configured": bool(settings.LINKEDIN_LI_AT and settings.LINKEDIN_JSESSIONID)
    }