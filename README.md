# RIPPLE

### Supply Chain Risk Sentinel for The Economic Times

---

> When China bans graphite exports, who bleeds — and who was already hedged?
> Ripple tells you in under five seconds.

---

## The Problem

Global supply chains are deeply interconnected but catastrophically opaque. When a geopolitical shock hits — an export ban, a shipping lane disruption, a commodity price surge — financial analysts scramble for hours assembling exposure reports from scattered filings and outdated spreadsheets. By the time the picture is clear, the market has already moved.

Traditional RAG systems make this worse. They retrieve text and generate plausible-sounding analysis, but they have no understanding of *corporate mitigations*. They flag every company that mentions "graphite" as at risk, ignoring the ones that hold six months of strategic inventory or locked forward contracts at pre-shock prices.

The result: noise. False alarms. Wasted editorial time.

---

## The Solution

Ripple is an **Autonomous Multi-Agent GraphRAG Engine** that maps the hidden topology of Indian industrial supply chains and applies a proprietary **Exposure Dampening Algorithm** to separate real casualties from hedged survivors.

It does not retrieve documents. It traverses a live knowledge graph of corporate dependencies, hedging contracts, inventory positions, and supplier networks — then synthesizes a precision-targeted intelligence dossier in real time.

---

## Architecture

Ripple operates as a three-agent cognitive swarm coordinated by a central orchestrator.

```
                    BREAKING NEWS HEADLINE
                            │
                    ┌───────▼───────┐
                    │  DIRECTOR     │   Agent 1: Parses shock event
                    │  AGENT        │   Extracts: commodity, region,
                    │  (Gemini 2.5) │   severity, affected materials
                    └───────┬───────┘
                            │
                    ┌───────▼───────┐
                    │  GRAPH        │   Agent 2: Traverses Neo4j
                    │  EXPLORER     │   Executes Cypher queries across
                    │  AGENT        │   Company→Commodity→Supplier subgraph
                    └───────┬───────┘
                            │
                    ┌───────▼───────┐
                    │  RISK         │   Agent 3: Synthesizes dossier
                    │  ANALYST      │   Applies dampening logic via LLM
                    │  AGENT        │   Classifies: Downside / Neutral / Upside
                    └───────┬───────┘
                            │
                    ┌───────▼───────┐
                    │  IMPACT       │
                    │  DOSSIER      │   Structured JSON with citations
                    └───────────────┘
```

### Agent 1 — Director Agent

Receives a raw breaking news headline. Uses Gemini 2.5 Flash with a constrained extraction prompt to decompose the event into structured parameters: primary commodity, affected region, event classification (export ban, tariff, supply disruption, etc.), severity grade, and a list of downstream commodity dependencies.

### Agent 2 — Graph Explorer Agent

Takes the Director's output and executes fuzzy-matched Cypher traversals against the Neo4j knowledge graph. Retrieves all companies with `DEPENDS_ON` relationships to the affected commodities, along with their dependency percentages, inventory buffer months, and any active `HEDGED_AGAINST` edges. This is the **Retrieval** phase of GraphRAG.

### Agent 3 — Risk Analyst Agent

Receives the full topological context from the Graph Explorer — every exposed company, their exact dependency metrics, inventory positions, and hedging instruments — and feeds it as a single structured context block to Gemini 2.5 Flash. The model simultaneously classifies all entities and generates analytical reasoning. This is the **Generation** phase of GraphRAG.

---

## The Exposure Dampening Engine

This is Ripple's core differentiator. Before any company is flagged as "at risk," the system evaluates three orthogonal dampening vectors extracted directly from corporate filings:

| Dampening Vector | What It Checks | Example |
|---|---|---|
| **Dependency Ratio** | What percentage of the company's COGS is tied to the affected commodity? Below 5% = filtered out entirely. | Exide Industries: 22% on Graphite (HIGH) |
| **Inventory Buffer** | How many months of raw material does the company hold on-site? Above 4 months = dampened to Neutral. | Tata Chemicals: 6 months graphite inventory (DAMPENED) |
| **Hedging Policy** | Does the company have forward contracts, dual-sourcing agreements, or vertical integration? | Maruti Suzuki: Dual-sourced steel from Tata Steel + JSW Steel (DAMPENED) |

Companies that survive all three filters with no mitigation are classified as **Downside Risk**. Companies with partial coverage are **Neutral**. Companies that are alternative producers of the disrupted commodity are flagged as **Upside Potential**.

---

## Knowledge Graph Schema

The Neo4j graph is populated through an automated ingestion pipeline that processes Annual Reports and financial disclosures via LLM-powered structured extraction.

```
(:Company)  ─[DEPENDS_ON {dependency_pct, source_page}]─>  (:Commodity)
(:Company)  ─[HEDGED_AGAINST {hedge_type, description}]─>  (:Commodity)
(:Company)  ─[SOURCED_FROM]─>  (:Supplier)
(:Supplier) ─[SUPPLIES]─>  (:Commodity)
```

**Current graph metrics:**

| Entity | Count |
|---|---|
| Companies | 20 |
| Commodities | 19 |
| Suppliers | 12 |
| Relationship Edges | 84 |

Every node and edge carries provenance metadata — source document name and page number — enabling journalists to verify any claim against the original filing.

---

## Data Ingestion Pipeline

Ripple includes a complete end-to-end document processing pipeline:

```
Annual Report (PDF/TXT)
        │
        ▼
   PDF Parser (pdfplumber)
   Extracts page-level text with positional markers
        │
        ▼
   LLM Extractor (Gemini 2.5 Flash)
   Structured entity extraction:
   - Company name, sector, ticker
   - Raw material dependencies with % of COGS
   - Supplier names and countries of origin
   - Hedging policies (forward contracts, dual-sourcing, inventory buffers)
   - Inventory months on hand
   - Source page citations for every extracted fact
        │
        ▼
   Graph Builder
   Idempotent MERGE operations into Neo4j
   Creates/updates all nodes and relationship edges
```

The pipeline enforces strict citation discipline. The LLM is instructed to extract only facts explicitly stated in the source text and attach a `source_page` to every claim. No inference, no hallucination.

---

## Validated Scenarios

The engine has been rigorously evaluated against five curated macroeconomic shock scenarios:

| Scenario | Commodity | Downside Risk (Unhedged) | Dampened / Neutral (Hedged) |
|---|---|---|---|
| China Graphite Export Ban | Graphite | Exide Industries, HEG Ltd, Graphite India | Tata Chemicals (6-month inventory buffer) |
| Red Sea Shipping Crisis | Crude Oil | Motherson Sumi, TVS Motor | — |
| Global Steel Price Surge | Steel | Ashok Leyland | Maruti Suzuki (dual-sourced via Tata Steel + JSW), Tata Motors (forward contracts) |
| Chile Lithium Restriction | Lithium | Amara Raja Energy | Tata Motors (low dependency, inventory buffer) |
| SE Asian Rubber Floods | Rubber | TVS Motor, Bajaj Auto | Hero MotoCorp (dual-sourced via MRF + CEAT) |

---

## Design Language — Swiss Editorial Noir

Ripple deliberately rejects the generic "AI dashboard" aesthetic. The interface is built on a custom design system we call **Swiss Editorial Noir** — inspired by the visual authority of broadsheet financial newspapers and the information density of Bloomberg terminals.

**Design decisions:**
- High-contrast dark theme with surgical accent colors (red for downside, muted gold for upside)
- Monospaced typography for data fields, editorial serif for headlines
- Brutalist exposed borders and mechanical reveal animations
- Zero decorative elements — every pixel carries information

---

## Technical Stack

| Layer | Technology |
|---|---|
| Orchestration & API | Python 3.9+, FastAPI |
| Knowledge Graph | Neo4j (Cypher query language) |
| LLM Intelligence | Google Gemini 2.5 Flash (via `google-genai` SDK) |
| Document Parsing | pdfplumber, raw text ingestion |
| Frontend | Vanilla HTML/CSS/JS — no frameworks, no build tools |
| API Key Management | Round-robin distribution across multiple keys |

---

## Installation

### Prerequisites
- Python 3.9+
- Neo4j Desktop or AuraDB (bolt://localhost:7687)
- Google Gemini API Key (free tier supported)

### Setup

```bash
git clone https://github.com/t6harsh/Ripple.git
cd Ripple
python -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cp .env.example .env
# Add your GOOGLE_API_KEY and NEO4J_PASSWORD to .env
```

### Initialize Graph and Ingest Data

```bash
export PYTHONPATH=.
python scripts/init_neo4j_schema.py
python scripts/run_pipeline.py
```

### Launch

```bash
export PYTHONPATH=.
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
```

Navigate to `http://localhost:8000` to access the Ripple Terminal.

### Run Automated Evaluation

```bash
python scripts/evaluate_scenarios.py
```

---

## Project Structure

```
Ripple/
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI entry point
│   │   ├── config.py                  # Environment configuration
│   │   ├── routers/
│   │   │   ├── analyse.py             # POST /analyse + GET /graph/stats
│   │   │   └── health.py              # Liveness probes
│   │   ├── services/
│   │   │   ├── agent_orchestrator.py   # Multi-Agent Swarm Orchestrator
│   │   │   ├── headline_analyser.py   # Director Agent (LLM headline parsing)
│   │   │   ├── risk_analyser.py       # Exposure Dampening Engine (Cypher queries)
│   │   │   ├── llm_extractor.py       # Structured entity extraction from documents
│   │   │   ├── graph_builder.py       # Neo4j graph population engine
│   │   │   ├── pdf_parser.py          # PDF/TXT page extraction
│   │   │   └── api_keys.py            # Round-robin API key management
│   │   ├── db/
│   │   │   └── neo4j_client.py        # Neo4j driver singleton
│   │   └── models/
│   │       └── schemas.py             # Pydantic request/response models
│   └── data/
│       └── annual_reports/            # Source Annual Report filings
├── frontend/
│   └── public/
│       ├── index.html                 # Swiss Editorial Noir interface
│       ├── style.css                  # Custom design system
│       └── app.js                     # Async DOM orchestration
├── scripts/
│   ├── seed_demo_data.py              # Graph seeding utility
│   ├── run_pipeline.py                # End-to-end ingestion pipeline
│   ├── evaluate_scenarios.py          # Automated scenario evaluation
│   └── init_neo4j_schema.py           # Database constraint initialization
├── TRD.md                             # Technical Requirements Document
└── README.md
```

---

Built for The Economic Times GenAI Hackathon 2025.
