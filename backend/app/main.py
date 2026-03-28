"""Ripple – FastAPI application entry-point."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from fastapi.staticfiles import StaticFiles

from backend.app.db.neo4j_client import Neo4jClient
from backend.app.routers import health, analyse


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown hooks."""
    # ── startup ──
    yield
    # ── shutdown ──
    Neo4jClient.close()


app = FastAPI(
    title="Ripple – Supply Chain Risk Sentinel",
    version="0.1.0",
    lifespan=lifespan,
)

# ── CORS (allow frontend dev server) ─────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ──────────────────────────────────
app.include_router(health.router)
app.include_router(analyse.router)

# ── Serve frontend static files ──────────────
import os
_frontend_dir = os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "public")
if os.path.isdir(_frontend_dir):
    app.mount("/", StaticFiles(directory=_frontend_dir, html=True), name="frontend")
