"""
Risk Analyser – the core "Exposure Dampening Logic" of Ripple.

Given a parsed shock event, this module:
  1. Queries Neo4j for all companies dependent on the affected commodity.
  2. Checks hedging relationships to identify mitigated risk.
  3. Classifies each company as Downside Risk / Upside Potential / Neutral.
  4. Attaches citation metadata for journalist verification.
"""

from typing import List
from backend.app.db.neo4j_client import Neo4jClient
from backend.app.models.schemas import ImpactEntry


# ─────────────────────────────────────────────────────────────
# 1. Graph Queries
# ─────────────────────────────────────────────────────────────

def _get_exposed_companies(commodities: List[str]) -> list:
    """
    Find all companies that DEPENDS_ON any of the given commodities.
    Returns list of dicts: company, commodity, dependency_pct,
                           source_page, source_document,
                           inventory_months, sector, ticker.
    """
    query = """
    MATCH (c:Company)-[r:DEPENDS_ON]->(m:Commodity)
    WHERE m.name IN $commodities
    RETURN c.name               AS company,
           c.sector             AS sector,
           c.ticker             AS ticker,
           c.inventory_months   AS inventory_months,
           m.name               AS commodity,
           r.dependency_pct     AS dependency_pct,
           r.source_page        AS source_page,
           r.source_document    AS source_document
    ORDER BY r.dependency_pct DESC
    """
    return Neo4jClient.run_query(query, {"commodities": commodities})


def _get_hedged_companies(commodities: List[str]) -> list:
    """
    Find all companies that have HEDGED_AGAINST any of the commodities.
    Returns list of dicts: company, commodity, hedge_type, description,
                           source_page, source_document.
    """
    query = """
    MATCH (c:Company)-[h:HEDGED_AGAINST]->(m:Commodity)
    WHERE m.name IN $commodities
    RETURN c.name           AS company,
           m.name           AS commodity,
           h.hedge_type     AS hedge_type,
           h.description    AS description,
           h.source_page    AS source_page,
           h.source_document AS source_document
    """
    return Neo4jClient.run_query(query, {"commodities": commodities})


def _get_suppliers(commodities: List[str], region: str) -> list:
    """
    Find suppliers from a specific region that supply the affected commodities.
    Used to identify potential "Upside" companies (non-exposed exporters).
    """
    query = """
    MATCH (s:Supplier)-[:SUPPLIES]->(m:Commodity)
    WHERE m.name IN $commodities AND s.country = $region
    RETURN s.name    AS supplier,
           s.country AS country,
           m.name    AS commodity
    """
    return Neo4jClient.run_query(query, {"commodities": commodities, "region": region})


def _get_alternative_producers(commodities: List[str], region: str) -> list:
    """
    Find companies that produce / export the same commodity but are NOT
    from the affected region — these are "Upside Potential" winners.
    """
    query = """
    MATCH (c:Company)-[r:DEPENDS_ON]->(m:Commodity)
    WHERE m.name IN $commodities
      AND r.dependency_pct >= 50
    OPTIONAL MATCH (c)-[:SOURCED_FROM]->(s:Supplier)
    WHERE s.country <> $region
    WITH c, m, r, collect(s.name) AS alt_suppliers
    WHERE size(alt_suppliers) > 0 OR c.sector CONTAINS 'Graphite'
       OR c.sector CONTAINS 'Electrode'
    RETURN c.name             AS company,
           c.sector           AS sector,
           m.name             AS commodity,
           r.dependency_pct   AS dependency_pct,
           r.source_page      AS source_page,
           r.source_document  AS source_document
    """
    return Neo4jClient.run_query(query, {"commodities": commodities, "region": region})


# ─────────────────────────────────────────────────────────────
# 2. Exposure Dampening Logic
# ─────────────────────────────────────────────────────────────

_SEVERITY_WEIGHTS = {"high": 1.0, "medium": 0.6, "low": 0.3}

# Inventory months above which risk is considered dampened
_INV_SAFE_THRESHOLD = 4.0

# Dependency percentage below which the company is low-priority
_DEP_MIN_THRESHOLD = 5.0


def _build_hedge_lookup(hedged: list) -> dict:
    """Build {company: {commodity: hedge_info}} lookup."""
    lookup = {}
    for h in hedged:
        lookup.setdefault(h["company"], {})[h["commodity"]] = h
    return lookup


def _make_citation(page, document) -> str:
    """Format a citation string."""
    parts = []
    if document:
        parts.append(f"Source: {document}")
    if page:
        parts.append(f"pg {page}")
    return ", ".join(parts) if parts else None


def analyse(shock: dict) -> List[ImpactEntry]:
    """
    Core analysis: given a parsed shock event, return the Impact Card entries.

    Args:
        shock: Output of headline_analyser.parse_headline().
               Keys: commodity, region, event_type, severity,
                     affected_commodities, summary.

    Returns:
        List of ImpactEntry objects sorted by category.
    """
    primary = shock.get("commodity", "")
    all_commodities = list(set(
        [primary] + shock.get("affected_commodities", [])
    ))
    region = shock.get("region", "")
    severity = shock.get("severity", "medium")
    sev_weight = _SEVERITY_WEIGHTS.get(severity, 0.6)

    # ── Fetch graph data ──────────────────────
    exposed = _get_exposed_companies(all_commodities)
    hedged = _get_hedged_companies(all_commodities)
    alt_producers = _get_alternative_producers(all_commodities, region)

    hedge_lookup = _build_hedge_lookup(hedged)

    entries: List[ImpactEntry] = []
    seen_companies = set()

    # ── Upside Potential: companies that are alternative producers ──
    alt_company_names = set()
    for alt in alt_producers:
        company = alt["company"]
        alt_company_names.add(company)

        if company in seen_companies:
            continue
        seen_companies.add(company)

        reason = (
            f"Non-{region} producer of {alt['commodity']} – "
            f"stands to gain as supply tightens ({alt.get('dependency_pct', '?')}% of output)"
        )
        entries.append(ImpactEntry(
            company=company,
            category="Upside Potential",
            reason=reason,
            confidence=round(0.8 * sev_weight, 2),
            citation=_make_citation(alt.get("source_page"), alt.get("source_document")),
        ))

    # ── Classify exposed companies ────────────
    for exp in exposed:
        company = exp["company"]
        commodity = exp["commodity"]

        if company in seen_companies:
            continue
        seen_companies.add(company)

        dep_pct = exp.get("dependency_pct") or 0
        inv_months = exp.get("inventory_months") or 0

        # Skip very low-exposure companies
        if dep_pct < _DEP_MIN_THRESHOLD:
            continue

        hedge_info = hedge_lookup.get(company, {}).get(commodity)
        has_hedge = hedge_info is not None
        has_inventory_buffer = inv_months >= _INV_SAFE_THRESHOLD

        # ── Determine category ────────────────
        if has_hedge and has_inventory_buffer:
            # Fully mitigated
            category = "Neutral"
            reason = (
                f"Risk hedged via {hedge_info.get('hedge_type', 'unknown')} – "
                f"{hedge_info.get('description', '')}. "
                f"Inventory buffer: {inv_months} months."
            )
            confidence = round(0.3 * sev_weight, 2)
            citation = _make_citation(
                hedge_info.get("source_page"), hedge_info.get("source_document")
            )
        elif has_hedge:
            # Partially mitigated
            category = "Neutral"
            reason = (
                f"Partially hedged via {hedge_info.get('hedge_type', 'unknown')}. "
                f"{hedge_info.get('description', '')}. "
                f"Limited inventory ({inv_months} months)."
            )
            confidence = round(0.5 * sev_weight, 2)
            citation = _make_citation(
                hedge_info.get("source_page"), hedge_info.get("source_document")
            )
        elif has_inventory_buffer:
            # Inventory buffer but no formal hedge
            category = "Neutral"
            reason = (
                f"{dep_pct}% dependency on {commodity}, "
                f"but has {inv_months} months of inventory as buffer."
            )
            confidence = round(0.4 * sev_weight, 2)
            citation = _make_citation(
                exp.get("source_page"), exp.get("source_document")
            )
        else:
            # No mitigation → Downside Risk
            category = "Downside Risk"
            reason = (
                f"High dependency ({dep_pct}%) on {commodity} with "
                f"only {inv_months} months inventory and no hedging strategy."
            )
            confidence = round(0.9 * sev_weight, 2)
            citation = _make_citation(
                exp.get("source_page"), exp.get("source_document")
            )

        entries.append(ImpactEntry(
            company=company,
            category=category,
            reason=reason,
            confidence=confidence,
            citation=citation,
        ))

    # ── Sort: Downside first, then Upside, then Neutral ──
    priority = {"Downside Risk": 0, "Upside Potential": 1, "Neutral": 2}
    entries.sort(key=lambda e: (priority.get(e.category, 3), -(e.confidence or 0)))

    return entries
