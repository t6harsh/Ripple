"""
Seed Demo Data – populates Neo4j with curated supply-chain graph
for the NIFTY Auto Index so that Ripple works without running the
full PDF→LLM pipeline.

Usage:
    source .venv/bin/activate
    python -m scripts.seed_demo_data

This creates ~15 companies, key commodities, suppliers, and all
relationships with realistic hedging / inventory metadata.
"""

from backend.app.db.neo4j_client import Neo4jClient

# ─────────────────────────────────────────────────────────────
# COMPANIES  (name, sector, ticker, inventory_months)
# ─────────────────────────────────────────────────────────────
COMPANIES = [
    ("Tata Motors", "Auto", "TATAMOTORS", 4.5),
    ("Mahindra & Mahindra", "Auto", "M&M", 3.0),
    ("Maruti Suzuki", "Auto", "MARUTI", 2.5),
    ("Bajaj Auto", "Auto", "BAJAJ-AUTO", 3.5),
    ("Hero MotoCorp", "Auto", "HEROMOTOCO", 2.0),
    ("Eicher Motors", "Auto", "EICHERMOT", 3.0),
    ("Ashok Leyland", "Auto", "ASHOKLEY", 2.8),
    ("TVS Motor", "Auto", "TVSMOTOR", 2.2),
    ("Exide Industries", "Auto Components", "EXIDEIND", 1.5),
    ("Amara Raja Energy", "Auto Components", "AMARAJABAT", 1.8),
    ("Motherson Sumi", "Auto Components", "MOTHERSON", 3.2),
    ("Bosch India", "Auto Components", "BOSCHLTD", 4.0),
    ("Tata Chemicals", "Chemicals", "TATACHEM", 6.0),
    ("HEG Ltd", "Graphite Electrodes", "HEG", 8.0),
    ("Graphite India", "Graphite Electrodes", "GRAPHITE", 7.5),
]

# ─────────────────────────────────────────────────────────────
# COMMODITIES  (name, category)
# ─────────────────────────────────────────────────────────────
COMMODITIES = [
    ("Graphite", "mineral"),
    ("Lithium", "mineral"),
    ("Steel", "metal"),
    ("Aluminium", "metal"),
    ("Copper", "metal"),
    ("Rubber", "polymer"),
    ("Lead", "metal"),
    ("Zinc", "metal"),
    ("Crude Oil", "energy"),
    ("Palladium", "metal"),
    ("Platinum", "metal"),
    ("Cobalt", "mineral"),
    ("Nickel", "metal"),
    ("Polypropylene", "polymer"),
    ("Glass", "other"),
]

# ─────────────────────────────────────────────────────────────
# SUPPLIERS  (name, country)
# ─────────────────────────────────────────────────────────────
SUPPLIERS = [
    ("China Graphite Co.", "China"),
    ("Syrah Resources", "Australia"),
    ("Ganfeng Lithium", "China"),
    ("SQM", "Chile"),
    ("Hindalco", "India"),
    ("Tata Steel", "India"),
    ("JSW Steel", "India"),
    ("Vedanta Zinc", "India"),
    ("MRF Rubber", "India"),
    ("CEAT Rubber", "India"),
    ("BASF Chemicals", "Germany"),
    ("Saudi Aramco", "Saudi Arabia"),
]

# ─────────────────────────────────────────────────────────────
# DEPENDS_ON  (company, commodity, dependency_pct, source_page, source_document)
# ─────────────────────────────────────────────────────────────
DEPENDS_ON = [
    # Graphite exposure
    ("Exide Industries", "Graphite", 22, 41, "Exide Industries FY24 Annual Report"),
    ("Amara Raja Energy", "Graphite", 18, 37, "Amara Raja FY24 Annual Report"),
    ("Tata Chemicals", "Graphite", 8, 55, "Tata Chemicals FY24 Annual Report"),
    ("HEG Ltd", "Graphite", 65, 12, "HEG FY24 Annual Report"),
    ("Graphite India", "Graphite", 72, 9, "Graphite India FY24 Annual Report"),

    # Lithium exposure
    ("Exide Industries", "Lithium", 15, 43, "Exide Industries FY24 Annual Report"),
    ("Amara Raja Energy", "Lithium", 20, 39, "Amara Raja FY24 Annual Report"),
    ("Tata Motors", "Lithium", 5, 78, "Tata Motors FY24 Annual Report"),

    # Steel
    ("Tata Motors", "Steel", 30, 42, "Tata Motors FY24 Annual Report"),
    ("Mahindra & Mahindra", "Steel", 28, 50, "M&M FY24 Annual Report"),
    ("Maruti Suzuki", "Steel", 32, 38, "Maruti FY24 Annual Report"),
    ("Ashok Leyland", "Steel", 35, 44, "Ashok Leyland FY24 Annual Report"),
    ("Eicher Motors", "Steel", 25, 31, "Eicher FY24 Annual Report"),

    # Aluminium
    ("Tata Motors", "Aluminium", 12, 45, "Tata Motors FY24 Annual Report"),
    ("Maruti Suzuki", "Aluminium", 10, 40, "Maruti FY24 Annual Report"),
    ("Bajaj Auto", "Aluminium", 15, 28, "Bajaj Auto FY24 Annual Report"),

    # Rubber
    ("TVS Motor", "Rubber", 14, 22, "TVS Motor FY24 Annual Report"),
    ("Hero MotoCorp", "Rubber", 12, 33, "Hero MotoCorp FY24 Annual Report"),
    ("Bajaj Auto", "Rubber", 10, 30, "Bajaj Auto FY24 Annual Report"),

    # Lead (batteries)
    ("Exide Industries", "Lead", 40, 38, "Exide Industries FY24 Annual Report"),
    ("Amara Raja Energy", "Lead", 45, 35, "Amara Raja FY24 Annual Report"),

    # Crude Oil (paints, plastics, logistics)
    ("Motherson Sumi", "Crude Oil", 8, 62, "Motherson FY24 Annual Report"),
    ("TVS Motor", "Crude Oil", 5, 25, "TVS Motor FY24 Annual Report"),

    # Copper
    ("Bosch India", "Copper", 12, 55, "Bosch FY24 Annual Report"),
    ("Motherson Sumi", "Copper", 18, 59, "Motherson FY24 Annual Report"),

    # Palladium / Platinum (catalytic converters)
    ("Tata Motors", "Palladium", 3, 82, "Tata Motors FY24 Annual Report"),
    ("Maruti Suzuki", "Palladium", 4, 45, "Maruti FY24 Annual Report"),
]

# ─────────────────────────────────────────────────────────────
# HEDGED_AGAINST  (company, commodity, hedge_type, description, page, doc)
# ─────────────────────────────────────────────────────────────
HEDGED_AGAINST = [
    ("Tata Motors", "Steel", "forward_contract",
     "Forward contracts covering Q3-Q4 FY24 steel purchases at ₹62,000/tonne",
     48, "Tata Motors FY24 Annual Report"),
    ("Tata Motors", "Aluminium", "forward_contract",
     "12-month forward contracts for aluminium at LME benchmark + 5%",
     49, "Tata Motors FY24 Annual Report"),
    ("Maruti Suzuki", "Steel", "dual_sourcing",
     "Dual sourcing from Tata Steel and JSW Steel to mitigate single-supplier risk",
     42, "Maruti FY24 Annual Report"),
    ("Tata Chemicals", "Graphite", "inventory_buffer",
     "Maintains 6 months strategic inventory of natural graphite",
     57, "Tata Chemicals FY24 Annual Report"),
    ("Exide Industries", "Lead", "forward_contract",
     "LME-linked forward contracts for 60% of quarterly lead requirement",
     40, "Exide Industries FY24 Annual Report"),
    ("Bajaj Auto", "Aluminium", "vertical_integration",
     "Captive aluminium die-casting facility commissioned in FY23",
     32, "Bajaj Auto FY24 Annual Report"),
    ("Hero MotoCorp", "Rubber", "dual_sourcing",
     "Sourcing from MRF and CEAT with quarterly price renegotiation clauses",
     35, "Hero MotoCorp FY24 Annual Report"),
    ("Bosch India", "Copper", "inventory_buffer",
     "Quarterly inventory buffer of 4 months for copper wiring harness inputs",
     58, "Bosch FY24 Annual Report"),
]

# ─────────────────────────────────────────────────────────────
# SUPPLIER → COMMODITY (supplies)
# ─────────────────────────────────────────────────────────────
SUPPLIES = [
    ("China Graphite Co.", "Graphite"),
    ("Syrah Resources", "Graphite"),
    ("Ganfeng Lithium", "Lithium"),
    ("SQM", "Lithium"),
    ("Hindalco", "Aluminium"),
    ("Tata Steel", "Steel"),
    ("JSW Steel", "Steel"),
    ("Vedanta Zinc", "Zinc"),
    ("MRF Rubber", "Rubber"),
    ("CEAT Rubber", "Rubber"),
    ("BASF Chemicals", "Cobalt"),
    ("Saudi Aramco", "Crude Oil"),
]

# ─────────────────────────────────────────────────────────────
# SOURCED_FROM  (company, supplier)
# ─────────────────────────────────────────────────────────────
SOURCED_FROM = [
    ("Exide Industries", "China Graphite Co."),
    ("Amara Raja Energy", "China Graphite Co."),
    ("HEG Ltd", "Syrah Resources"),
    ("Graphite India", "Syrah Resources"),
    ("Tata Motors", "Tata Steel"),
    ("Tata Motors", "Hindalco"),
    ("Maruti Suzuki", "Tata Steel"),
    ("Maruti Suzuki", "JSW Steel"),
    ("Ashok Leyland", "JSW Steel"),
    ("TVS Motor", "MRF Rubber"),
    ("Hero MotoCorp", "MRF Rubber"),
    ("Hero MotoCorp", "CEAT Rubber"),
    ("Bajaj Auto", "Hindalco"),
    ("Motherson Sumi", "Saudi Aramco"),
    ("Exide Industries", "Ganfeng Lithium"),
    ("Amara Raja Energy", "SQM"),
]


def seed():
    """Populate Neo4j with the curated demo dataset."""
    print("🌱 Seeding Ripple demo data …\n")

    # Companies
    for name, sector, ticker, inv in COMPANIES:
        Neo4jClient.run_query(
            """
            MERGE (c:Company {name: $name})
            SET c.sector = $sector, c.ticker = $ticker,
                c.inventory_months = $inv
            """,
            {"name": name, "sector": sector, "ticker": ticker, "inv": inv},
        )
    print(f"   ✅ {len(COMPANIES)} companies")

    # Commodities
    for name, cat in COMMODITIES:
        Neo4jClient.run_query(
            "MERGE (m:Commodity {name: $name}) SET m.category = $cat",
            {"name": name, "cat": cat},
        )
    print(f"   ✅ {len(COMMODITIES)} commodities")

    # Suppliers
    for name, country in SUPPLIERS:
        Neo4jClient.run_query(
            "MERGE (s:Supplier {name: $name}) SET s.country = $country",
            {"name": name, "country": country},
        )
    print(f"   ✅ {len(SUPPLIERS)} suppliers")

    # DEPENDS_ON
    for company, commodity, dep_pct, page, doc in DEPENDS_ON:
        Neo4jClient.run_query(
            """
            MATCH (c:Company {name: $company})
            MATCH (m:Commodity {name: $commodity})
            MERGE (c)-[r:DEPENDS_ON]->(m)
            SET r.dependency_pct = $dep, r.source_page = $page,
                r.source_document = $doc
            """,
            {"company": company, "commodity": commodity,
             "dep": dep_pct, "page": page, "doc": doc},
        )
    print(f"   ✅ {len(DEPENDS_ON)} DEPENDS_ON edges")

    # HEDGED_AGAINST
    for company, commodity, htype, desc, page, doc in HEDGED_AGAINST:
        Neo4jClient.run_query(
            """
            MATCH (c:Company {name: $company})
            MERGE (m:Commodity {name: $commodity})
            MERGE (c)-[r:HEDGED_AGAINST]->(m)
            SET r.hedge_type = $htype, r.description = $desc,
                r.source_page = $page, r.source_document = $doc
            """,
            {"company": company, "commodity": commodity,
             "htype": htype, "desc": desc, "page": page, "doc": doc},
        )
    print(f"   ✅ {len(HEDGED_AGAINST)} HEDGED_AGAINST edges")

    # SUPPLIES
    for supplier, commodity in SUPPLIES:
        Neo4jClient.run_query(
            """
            MATCH (s:Supplier {name: $supplier})
            MATCH (m:Commodity {name: $commodity})
            MERGE (s)-[r:SUPPLIES]->(m)
            """,
            {"supplier": supplier, "commodity": commodity},
        )
    print(f"   ✅ {len(SUPPLIES)} SUPPLIES edges")

    # SOURCED_FROM
    for company, supplier in SOURCED_FROM:
        Neo4jClient.run_query(
            """
            MATCH (c:Company {name: $company})
            MATCH (s:Supplier {name: $supplier})
            MERGE (c)-[r:SOURCED_FROM]->(s)
            """,
            {"company": company, "supplier": supplier},
        )
    print(f"   ✅ {len(SOURCED_FROM)} SOURCED_FROM edges")

    print("\n🎉 Demo data seeded successfully!")
    print("   Run `MATCH (n) RETURN labels(n), count(n)` in Neo4j Browser to verify.")


if __name__ == "__main__":
    seed()
