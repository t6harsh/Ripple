# Technical Requirements Document (TRD)
## Ripple: The Supply Chain Risk Sentinel

### 1. Introduction
**Problem:** Financial journalists lack structured context when a supply shock hits, leading to generic "panic" reporting instead of nuanced "Winners vs. Losers" insights.  
**Solution:** Ripple is a domain-specific GraphRAG system that understands Risk Mitigation. By applying "Exposure Dampening Logic" based on extracted inventory levels and hedging strategies, it generates accurate and verified "ET Impact Cards" for journalists in seconds.

### 2. System Architecture
Ripple consists of three core layers:
1. **Facts Layer (Pre-Indexed Graph):** Ingestion of FY23-24 Annual Reports of Top 30 Indian Auto Component Companies. PDF extraction via LLMs identifies supplier dependencies, raw materials, and reported hedging policies. Data is stored in a Neo4j Graph Database.
2. **Logic Layer (Risk Mitigation Checks):** Unlike keyword-based bots, Ripple uses LLM-extracted mitigation signals to prevent false alarms. Uses 5 curated "Shock Scenarios" to test the reasoning.
3. **Confidence Layer:** Graph outputs are directly tied to source citations (e.g., page numbers from annual reports) for quick journalist verification.

### 3. Application Interface
- **Input:** A breaking headline pasted by the journalist.
- **Process:** Ripple queries the Neo4j graph of the NIFTY Auto Index.
- **Output:** The "ET Impact Card", showing:
  - **Downside Risk:** e.g., High dependency, low inventory.
  - **Upside Potential:** e.g., Non-exposed competitors.
  - **Neutral:** e.g., Hedged risk via forward contracts.

### 4. Technology Stack
- **Graph Database:** Neo4j (local or cloud).
- **LLM/AI Engine:** OpenAI / Gemini / Anthropic (for extraction and reasoning).
- **Backend API:** Python (FastAPI/Flask) or Node.js (Express).
- **Frontend Dashboard:** React / Next.js/ Vanilla JS with styling to generate premium visualization cards.
- **Document Processing:** Tools to process PDFs into structured text (e.g., PyPDF2, pdfplumber, LlamaParse).

### 5. Task Breakdown (Execution Plan)
To ensure systematic progress, the project is divided into actionable tasks:

**Phase 1: Project Setup & Infrastructure**
- Initialize repository and folder structure.
- Set up Neo4j instance.
- Configure environment variables and API keys (LLM, Database).

**Phase 2: Data Pipeline ("Facts Layer")**
- Implement PDF ingestion scripts for Annual Reports.
- Build LLM prompts and extraction logic for dependencies, materials, hedging policies, and citations.
- Create Neo4j insertion scripts (Nodes: Companies, Commodities, Suppliers; Edges: DEPENDS_ON, HEDGED_AGAINST with confidence citations).

**Phase 3: Logic Engine ("Logic & Confidence Layers")**
- Develop standard graph queries for traversal based on a selected commodity / region.
- Implement the "Exposure Dampening Logic" to classify Risk into Downside, Upside, or Neutral.
- Validate citation pipeline mapping responses back to original documents.

**Phase 4: API & Frontend Development ("Application")**
- Build the Backend API to receive headlines, parse the shock event, execute logic, and return graph data.
- Develop the Frontend UI where journalists can input headlines.
- Design and integrate the "ET Impact Card" view visually representing the findings.

**Phase 5: Testing & Evaluation**
- Run the 5 curated "Shock Scenarios" (including the "Graphite Ban" and "Red Sea Crisis").
- Evaluate against baseline queries to verify false alarm reduction.
- Verify end-to-end latency ("Headline" to "Verified Chart" under 10 seconds).
