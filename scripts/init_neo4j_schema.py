"""
Neo4j Schema Initialisation
Run once to set up constraints and indexes for the Ripple graph.
"""

from backend.app.db.neo4j_client import Neo4jClient


SCHEMA_STATEMENTS = [
    # ── Uniqueness constraints ──
    "CREATE CONSTRAINT company_name IF NOT EXISTS FOR (c:Company) REQUIRE c.name IS UNIQUE",
    "CREATE CONSTRAINT commodity_name IF NOT EXISTS FOR (m:Commodity) REQUIRE m.name IS UNIQUE",
    "CREATE CONSTRAINT supplier_name IF NOT EXISTS FOR (s:Supplier) REQUIRE s.name IS UNIQUE",

    # ── Indexes for faster traversal ──
    "CREATE INDEX company_sector IF NOT EXISTS FOR (c:Company) ON (c.sector)",
    "CREATE INDEX commodity_category IF NOT EXISTS FOR (m:Commodity) ON (m.category)",
]


def init_schema():
    """Apply all schema statements idempotently."""
    for stmt in SCHEMA_STATEMENTS:
        Neo4jClient.run_query(stmt)
    print("✅ Neo4j schema initialised.")


if __name__ == "__main__":
    init_schema()
