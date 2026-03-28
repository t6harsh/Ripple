"""Health-check endpoints."""

from fastapi import APIRouter
from backend.app.db.neo4j_client import Neo4jClient

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health():
    """Quick liveness probe."""
    return {"status": "ok"}


@router.get("/health/neo4j")
async def health_neo4j():
    """Check Neo4j connectivity."""
    connected = Neo4jClient.verify_connectivity()
    return {
        "status": "connected" if connected else "unreachable",
        "neo4j": connected,
    }
