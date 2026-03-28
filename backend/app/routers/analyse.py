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
from backend.app.services.headline_analyser import parse_headline
from backend.app.services.risk_analyser import analyse
from backend.app.db.neo4j_client import Neo4jClient

router = APIRouter(tags=["Analysis"])


@router.post("/analyse", response_model=ImpactCardResponse)
async def analyse_headline(req: HeadlineRequest):
    """
    Accept a breaking news headline and return the ET Impact Card.

    Steps:
      1. Parse headline → structured shock event (via Gemini)
      2. Query Neo4j graph for affected companies
      3. Apply Exposure Dampening Logic
      4. Return categorised Impact Card
    """
    if not req.headline or not req.headline.strip():
        raise HTTPException(status_code=400, detail="headline is required")

    try:
        # Step 1 – parse the headline
        shock = parse_headline(req.headline.strip())
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Failed to parse headline via LLM: {exc}",
        )

    try:
        # Steps 2 & 3 – graph queries + risk classification
        entries = analyse(shock)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Risk analysis failed: {exc}",
        )

    return ImpactCardResponse(
        headline=req.headline.strip(),
        commodity=shock.get("commodity", "Unknown"),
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
