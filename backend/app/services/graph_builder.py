"""
Graph Builder – takes structured LLM extraction output and
creates / merges nodes and relationships in Neo4j.

Node types:
  (:Company)   – name, sector, ticker, hedging_policy, inventory_months
  (:Commodity)  – name, category
  (:Supplier)   – name, country

Relationship types:
  (:Company)-[:DEPENDS_ON]->(:Commodity)
      props: dependency_pct, source_page, source_document
  (:Supplier)-[:SUPPLIES]->(:Commodity)
      props: source_page, source_document
  (:Company)-[:SOURCED_FROM]->(:Supplier)
      props: source_page, source_document
  (:Company)-[:HEDGED_AGAINST]->(:Commodity)
      props: hedge_type, description, source_page, source_document
"""

from typing import List
from backend.app.db.neo4j_client import Neo4jClient


def _merge_company(extraction: dict, document_name: str):
    """Create or update a Company node."""
    query = """
    MERGE (c:Company {name: $name})
    SET c.sector   = coalesce($sector, c.sector),
        c.ticker   = coalesce($ticker, c.ticker),
        c.inventory_months = coalesce($inv_months, c.inventory_months),
        c.inventory_source_page = coalesce($inv_page, c.inventory_source_page),
        c.source_document = $doc
    RETURN c.name AS name
    """
    Neo4jClient.run_query(query, {
        "name": extraction.get("company_name", "Unknown"),
        "sector": extraction.get("sector"),
        "ticker": extraction.get("ticker"),
        "inv_months": extraction.get("inventory_months"),
        "inv_page": extraction.get("inventory_source_page"),
        "doc": document_name,
    })


def _merge_commodities(extraction: dict, document_name: str):
    """Create Commodity nodes and DEPENDS_ON edges."""
    company = extraction.get("company_name", "Unknown")
    for rm in extraction.get("raw_materials", []):
        # Merge the commodity node
        Neo4jClient.run_query(
            """
            MERGE (m:Commodity {name: $name})
            SET m.category = coalesce($cat, m.category)
            """,
            {"name": rm["commodity"], "cat": rm.get("category")},
        )
        # Create the dependency edge
        Neo4jClient.run_query(
            """
            MATCH (c:Company {name: $company})
            MATCH (m:Commodity {name: $commodity})
            MERGE (c)-[r:DEPENDS_ON]->(m)
            SET r.dependency_pct  = coalesce($dep_pct, r.dependency_pct),
                r.source_page     = $page,
                r.source_document = $doc
            """,
            {
                "company": company,
                "commodity": rm["commodity"],
                "dep_pct": rm.get("dependency_pct"),
                "page": rm.get("source_page"),
                "doc": document_name,
            },
        )


def _merge_suppliers(extraction: dict, document_name: str):
    """Create Supplier nodes and SUPPLIES / SOURCED_FROM edges."""
    company = extraction.get("company_name", "Unknown")
    for sup in extraction.get("suppliers", []):
        if not sup.get("name"):
            continue
        # Merge supplier
        Neo4jClient.run_query(
            """
            MERGE (s:Supplier {name: $name})
            SET s.country = coalesce($country, s.country)
            """,
            {"name": sup["name"], "country": sup.get("country")},
        )
        # SOURCED_FROM: company -> supplier
        Neo4jClient.run_query(
            """
            MATCH (c:Company {name: $company})
            MATCH (s:Supplier {name: $supplier})
            MERGE (c)-[r:SOURCED_FROM]->(s)
            SET r.source_page = $page, r.source_document = $doc
            """,
            {
                "company": company,
                "supplier": sup["name"],
                "page": sup.get("source_page"),
                "doc": document_name,
            },
        )
        # SUPPLIES: supplier -> commodity
        for commodity in sup.get("commodities_supplied", []):
            Neo4jClient.run_query(
                """
                MATCH (s:Supplier {name: $supplier})
                MERGE (m:Commodity {name: $commodity})
                MERGE (s)-[r:SUPPLIES]->(m)
                SET r.source_page = $page, r.source_document = $doc
                """,
                {
                    "supplier": sup["name"],
                    "commodity": commodity,
                    "page": sup.get("source_page"),
                    "doc": document_name,
                },
            )


def _merge_hedging(extraction: dict, document_name: str):
    """Create HEDGED_AGAINST edges between Company and Commodity."""
    company = extraction.get("company_name", "Unknown")
    for hedge in extraction.get("hedging_policies", []):
        commodity = hedge.get("commodity_covered")
        if not commodity:
            continue
        Neo4jClient.run_query(
            """
            MATCH (c:Company {name: $company})
            MERGE (m:Commodity {name: $commodity})
            MERGE (c)-[r:HEDGED_AGAINST]->(m)
            SET r.hedge_type      = $htype,
                r.description     = $desc,
                r.source_page     = $page,
                r.source_document = $doc
            """,
            {
                "company": company,
                "commodity": commodity,
                "htype": hedge.get("type"),
                "desc": hedge.get("description"),
                "page": hedge.get("source_page"),
                "doc": document_name,
            },
        )


def ingest_extraction(extraction: dict, document_name: str):
    """
    Ingest a single LLM extraction result into Neo4j.

    Args:
        extraction: Parsed JSON from llm_extractor.
        document_name: Friendly document label for citations.
    """
    if "error" in extraction:
        print(f"⚠️  Skipping errored chunk: {extraction['error']}")
        return

    _merge_company(extraction, document_name)
    _merge_commodities(extraction, document_name)
    _merge_suppliers(extraction, document_name)
    _merge_hedging(extraction, document_name)
    print(f"✅ Ingested data for: {extraction.get('company_name', '?')}")


def ingest_all(extractions: List[dict], document_name: str):
    """Ingest a list of extraction results (multiple chunks of one PDF)."""
    for ext in extractions:
        ingest_extraction(ext, document_name)
