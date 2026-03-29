"""
Agent Orchestrator – A lightweight Multi-Agent framework utilizing Gemini 2.5 Flash.

This replaces the strictly sequential logic to provide actual GraphRAG capabilities.
It employs 3 autonomous Agents:
  1. DirectorAgent: Parses breaking news to find the shock.
  2. GraphExplorerAgent: Extracts raw subgraph data from Neo4j based on the Director's query.
  3. RiskAnalystAgent: Generates the final reasoning and dossier entries using LLM context (the generation phase of GraphRAG).
"""

import os
from google import genai
from typing import List

from backend.app.models.schemas import ImpactEntry
from backend.app.services.headline_analyser import parse_headline
from backend.app.services.risk_analyser import _get_exposed_companies, _get_hedged_companies, _build_hedge_lookup, _make_citation
from backend.app.services.api_keys import get_random_api_key

model_id = "gemini-3.1-flash-lite-preview"


class DirectorAgent:
    """Agent 1: Interprets breaking news."""
    @staticmethod
    def run(headline: str) -> dict:
        # Uses the existing LLM parser to extract commodity, region, severity.
        return parse_headline(headline)


class GraphExplorerAgent:
    """Agent 2: Queries the Knowledge Graph."""
    @staticmethod
    def run(shock_data: dict) -> dict:
        primary = shock_data.get("commodity", "")
        all_commodities = list(set([primary] + shock_data.get("affected_commodities", [])))
        
        exposed = _get_exposed_companies(all_commodities)
        hedged = _get_hedged_companies(all_commodities)
        
        return {
            "exposed": exposed,
            "hedged": hedged,
            "shock_data": shock_data
        }


class RiskAnalystAgent:
    """Agent 3: Synthesizes graph context into final reasoning via LLM."""
    @staticmethod
    def run(context: dict) -> List[ImpactEntry]:
        import json
        shock = context["shock_data"]
        exposed = context["exposed"]
        hedge_lookup = _build_hedge_lookup(context["hedged"])
        
        severity = shock.get("severity", "medium")
        sev_w = {"high": 1.0, "medium": 0.6, "low": 0.3}.get(severity, 0.6)
        
        entries = []
        
        # Filter relevant companies up front
        relevant_companies = []
        for exp in exposed:
            if exp.get("dependency_pct", 0) >= 5.0:
                relevant_companies.append(exp)
                
        if not relevant_companies:
            return []
            
        # Build prompt context listing all companies
        companies_ctx = ""
        for exp in relevant_companies:
            company = exp["company"]
            commodity = exp["commodity"]
            dep_pct = exp.get("dependency_pct", 0)
            inv_months = exp.get("inventory_months", 0)
            hedge = hedge_lookup.get(company, {}).get(commodity, {})
            hedge_str = f"Hedged via {hedge.get('hedge_type')}: {hedge.get('description')}" if hedge else "No active hedge detected."
            
            companies_ctx += f"\\n- Company: {company} | Dep: {dep_pct}% on {commodity} | Inv: {inv_months} months | Hedge: {hedge_str}"

        prompt = f"""
        You are a Financial Supply Chain Analyst.
        A shock event has occurred: "{shock.get('summary')}" affecting commodities (Severity: {severity}).
        
        Analyze the impact on these companies simultaneously based on their exposure metrics:
        {companies_ctx}
        
        Task:
        For EACH company, classify the impact as EXACTLY ONE of: "Downside Risk", "Neutral", or "Upside Potential".
        Provide a 1-sentence analytical reason (max 25 words).
        
        Output strictly as a JSON array. Do not include anything else.
        Format:
        [
          {{"company": "Name", "category": "Downside Risk", "reason": "High dependency and no hedge."}}
        ]
        """
        
        try:
            client = genai.Client(api_key=get_random_api_key())
            response = client.models.generate_content(
                model=model_id,
                contents=prompt,
                config={"temperature": 0.2, "response_mime_type": "application/json"}
            )
            data = json.loads(response.text.strip())
            
            for item in data:
                company = item.get("company")
                category = item.get("category", "Neutral")
                reason = item.get("reason", "")
                
                exp = next((x for x in relevant_companies if x["company"] == company), None)
                if not exp:
                    continue
                
                if category == "Downside Risk":
                    conf = 0.9 * sev_w
                elif category == "Neutral":
                    conf = 0.4 * sev_w
                else: 
                    conf = 0.8 * sev_w
                    
                entries.append(ImpactEntry(
                    company=company,
                    category=category,
                    reason=reason,
                    confidence=conf,
                    citation=_make_citation(exp.get("source_page"), exp.get("source_document"))
                ))
        except Exception as e:
            print(f"Agent failed to generate dossier: {e}")
            
        # Priority mapping
        priority = {"Downside Risk": 0, "Upside Potential": 1, "Neutral": 2}
        entries.sort(key=lambda e: (priority.get(e.category, 3), -(e.confidence or 0)))
        return entries


def orchestrate_analysis(headline: str) -> List[ImpactEntry]:
    """The Swarm Orchestrator tying the autonomous agents together."""
    # 1. Director identifies the parameters
    shock_data = DirectorAgent.run(headline)
    
    # 2. Graph Explorer retrieves context
    graph_context = GraphExplorerAgent.run(shock_data)
    
    # 3. Risk Analyst generates final insights using LLM
    final_dossier = RiskAnalystAgent.run(graph_context)
    
    return final_dossier, shock_data
