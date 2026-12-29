"""Serve the static frontend alongside the API after a frontend build."""

from pathlib import Path

from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.main import app

_EXPORT = Path(__file__).resolve().parents[2] / "frontend" / "out"
if not (_EXPORT / "index.html").is_file():
    raise RuntimeError("Build the frontend with npm run build before starting app.serve.")


@app.get("/", include_in_schema=False)
def frontend_home():
    return FileResponse(_EXPORT / "index.html")


@app.get("/index.txt", include_in_schema=False)
def frontend_home_data():
    return FileResponse(_EXPORT / "index.txt", media_type="text/plain")


app.mount("/_next", StaticFiles(directory=_EXPORT / "_next"), name="frontend-assets")
app.mount("/methodology", StaticFiles(directory=_EXPORT / "methodology", html=True), name="methodology")
app.mount("/privacy", StaticFiles(directory=_EXPORT / "privacy", html=True), name="privacy")
