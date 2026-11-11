# app.py
import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from dotenv import load_dotenv

# Load environment configuration
load_dotenv()

# Initialize FastAPI application
app = FastAPI(
    title="Silicon-Copilot: Prompt-to-Silicon Virtual Lab",
    description="Neuro-Symbolic LLM-to-Hardware Virtual Lab & Wi-Fi Edge Bridge",
    version="2.0.0"
)

# Base directory paths
BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"
STATIC_DIR = FRONTEND_DIR / "static"
TEMPLATES_DIR = FRONTEND_DIR / "templates"

# Mount static asset directory (CSS, JS, images)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Import and register backend API routes
from backend.routes import router as api_router
app.include_router(api_router)

# Root route serving frontend SPA
@app.get("/", response_class=FileResponse)
async def index():
    return FileResponse(str(TEMPLATES_DIR / "index.html"))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=5000, reload=True)
