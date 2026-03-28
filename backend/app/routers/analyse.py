"""
Analyse Router – the main API endpoint for Ripple.

POST /analyse
  Body: { "headline": "China restricts Graphite exports" }
  Returns: ImpactCardResponse with categorised entries.

GET /graph/stats
  Returns: graph node/edge counts for dashboard display.
"""

from fastapi import APIRouter, HTTPException
from backend.app.models.schemas import HeadlineRequest, ImpactCardResponse
from backend.app.services.agent_orchestrator import orchestrate_analysis
from backend.app.db.neo4j_client import Neo4jClient

router = APIRouter(tags=["Analysis"])


@router.post("/analyse", response_model=ImpactCardResponse)
async def analyse_headline_endpoint(req: HeadlineRequest):
    """
    Accept a breaking news headline and return the ET Impact Card using Multi-Agent GraphRAG.
    """
    if not req.headline or not req.headline.strip():
        raise HTTPException(status_code=400, detail="headline is required")

    try:
        # Trigger the Agent Swarm Orchestrator
        entries, shock_data = orchestrate_analysis(req.headline.strip())
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Multi-Agent GraphRAG execution failed: {exc}",
        )

    return ImpactCardResponse(
        headline=req.headline.strip(),
        commodity=shock_data.get("commodity", "Unknown"),
        entries=entries,
    )


@router.get("/graph/stats")
async def graph_stats():
    """Return basic graph statistics for the dashboard."""
    try:
        nodes = Neo4jClient.run_query(
            "MATCH (n) RETURN labels(n)[0] AS label, count(n) AS count"
        )
        edges = Neo4jClient.run_query(
            "MATCH ()-[r]->() RETURN type(r) AS type, count(r) AS count"
        )
        return {"nodes": nodes, "edges": edges}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
