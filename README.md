# Ripple: Supply Chain Risk Sentinel

A high-performance algorithmic intelligence tool built for The Economic Times GenAI Hackathon. Ripple analyzes breaking news headlines and instantly charts the secondary "Winners and Losers" across complex, multi-tiered global supply chains.

## Overview

Financial supply chains are deeply interconnected but poorly mapped in real-time. When a macroeconomic shock occurs (e.g., a commodity export ban or a critical shipping route disruption), analysts often spend hours or days compiling exposure reports. 

Ripple solves this latency using a **Graph Retrieval-Augmented Generation (GraphRAG)** architecture. By ingesting public Annual Reports into a Neo4j knowledge graph and layering an "Exposure Dampening Engine" over the top, Ripple provides highly accurate, dampened downstream impacts in under five seconds.

---

## System Architecture

Ripple operates via a three-layered cognitive pipeline:

### 1. The Facts Layer (Ingestion & Ontology)
Annual Reports and financial filings are ingested via PDF parsers. We utilize Google's Gemini 2.5 models to extract highly structured supplier-buyer relationships, dependency percentages, and critical raw material exposures. This data is idempotently seeded into a persistent Neo4j instance.

### 2. The Logic Layer (Exposure Dampening Engine)
Traditional RAG models are prone to hallucinated "false alarms" because they do not account for corporate mitigations. Ripple evaluates three distinct edge properties before flagging a company as a "Risk":
*   **Inventory Buffers:** Does the company hold enough strategic inventory to outlast the shock?
*   **Dependency Ratios:** Is the affected commodity a critical percentage of their Cost of Goods Sold?
*   **Hedging Policies:** (e.g., dual-sourcing contracts, long-term price locks).

### 3. The Presentation Layer (Swiss Editorial Noir)
Ripple rejects generic "AI-slop" aesthetics. The frontend is built on a custom "Swiss Editorial Brutalism" design language. It utilizes high-contrast typography, strict grid exposed borders, and brutalist animations to mirror the severity and authority of a high-stakes journalistic data terminal.

---

## Core Scenarios & Validation

The algorithm has been heavily evaluated against five curated supply chain shocks to prove the efficacy of the Exposure Dampening logic. 

| Scenario | Affected Commodity | Verified Outcome (Risk/Dampened) |
| :--- | :--- | :--- |
| **CHN Graphite Export Ban** | Graphite | Exide Industries (High Risk) / Tata Chemicals (Damped via Inventory) |
| **Red Sea Crisis** | Crude Oil | Motherson Sumi (High Risk) |
| **Steel Supply Shortage** | Steel | Ashok Leyland (High Risk) / Maruti Suzuki (Damped via Dual-Sourcing) |
| **Chile Lithium Disruption** | Lithium | Amara Raja Energy (High Risk) / Tata Motors (Damped via Inventory) |
| **SE Asian Rubber Floods** | Rubber | TVS Motor (High Risk) / Hero MotoCorp (Damped via Dual-Sourcing) |

*Average pipeline latency across all scenarios is ~4.2 seconds.*

---

## Technical Stack

*   **Logic Engine & Orchestration:** Python 3.9+, FastAPI
*   **Knowledge Graph Database:** Neo4j (Cypher)
*   **Large Language Models:** Google Gemini 2.5 Flash / Gemini 2.5 Pro (via `google-genai`)
*   **Frontend UI:** Vanilla HTML, CSS (CSS Variables, Grid, clip-path animations), Vanilla JavaScript
*   **Data Parsers:** `pdfplumber`

---

## Installation & Deployment

### Prerequisites
*   Python 3.9+
*   Neo4j Desktop or Neo4j AuraDB (running on default `bolt://localhost:7687`)
*   Google Gemini API Key

### Configuration
1. Clone the repository and navigate to the project directory.
2. Formulate your execution environment.
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r backend/requirements.txt
   ```
3. Copy the environment template and seed your credentials.
   ```bash
   cp .env.example .env
   # Edit .env to add your GOOGLE_API_KEY and NEO4J_PASSWORD
   ```

### Execution
Initialize the backend server. The frontend application is served statically via FastAPI.
```bash
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
```
Navigate to `http://localhost:8000` to access the Ripple Terminal.

#### Running Automated Scenario Evaluations
To test the engine's dampening logic automatically against the 5 critical scenarios, execute the evaluation script from the root directory:
```bash
python scripts/evaluate_scenarios.py
```

---

## Project Structure

```text
Ripple/
├── backend/
│   ├── app/
│   │   ├── main.py                 # FastAPI Application entry point
│   │   ├── config.py               # Environment configuration
│   │   ├── routers/                # API Endpoints (/analyse, /health)
│   │   ├── services/               # Core Logic (LLM, Graph Builder, Dampening Engine)
│   │   ├── db/                     # Neo4j Singleton Driver
│   │   └── models/                 # Pydantic Schemas
│   └── data/                       # Source PDFs and Annual Reports
├── frontend/
│   └── public/
│       ├── index.html              # Central UI structure
│       ├── style.css               # Swiss Editorial Noir design system
│       └── app.js                  # Asynchronous DOM manipulation
├── scripts/
│   ├── seed_demo_data.py           # Ingest demo data into Neo4j
│   ├── evaluate_scenarios.py       # Algorithmic accuracy validator
│   └── init_neo4j_schema.py        # Database constraint initializer
└── TRD.md                          # Technical Requirements Document
```

---

**Built by Team OG for The Economic Times GenAI Hackathon 2024.**
