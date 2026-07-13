from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from app.api import auth, dashboard, resources
from app.core.config import get_settings

settings = get_settings()
BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="API de gestion opérationnelle, coopérative et environnementale de COEVAD.",
)

app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(resources.router)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/health", tags=["Système"])
def health():
    return {"status": "ok", "service": settings.app_name}


@app.get("/api/public-config", tags=["Système"])
def public_config():
    return {"demo_mode": settings.environment.lower() != "production", "app_name": settings.app_name}


@app.get("/", include_in_schema=False)
def frontend():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/{full_path:path}", include_in_schema=False)
def frontend_fallback(full_path: str):
    if full_path.startswith("api/") or full_path in {"docs", "redoc", "openapi.json"}:
        from fastapi import HTTPException
        raise HTTPException(status_code=404)
    return FileResponse(STATIC_DIR / "index.html")
