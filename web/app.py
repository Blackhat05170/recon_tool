from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

from core.engine import run_recon
from core.planner import build_recon_plan


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="black_recon")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/", response_class=HTMLResponse)
def index():
    return (STATIC_DIR / "index.html").read_text(encoding="utf-8")


@app.get("/api/recon")
def recon(query: str = Query(..., min_length=1)):
    return run_recon(query, autonomous=False)


@app.get("/api/plan")
def plan(query: str = Query(..., min_length=1), autonomous: bool = False):
    return build_recon_plan(query, autonomous=autonomous)


@app.get("/api/autonomous")
def autonomous(query: str = Query(..., min_length=1)):
    plan = build_recon_plan(query, autonomous=True)
    report = run_recon(query, autonomous=True)
    return {
        "mode": "autonomous",
        "plan": plan,
        "report": report,
    }
