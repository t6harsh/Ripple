"""
Headline Analyser – uses Gemini to parse a breaking news headline
and extract the structured shock-event entities needed for graph
traversal.

Input:  "China restricts Graphite exports"
Output: { "commodity": "Graphite", "region": "China",
          "event_type": "export_ban", "severity": "high" }
"""

import json
from google import genai
from google.genai import types
from backend.app.config import settings

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.GOOGLE_API_KEY)
    return _client


HEADLINE_SYSTEM_PROMPT = """\
You are a financial-news parsing engine.
Given a breaking news headline, extract the supply-chain shock event.

Return ONLY valid JSON – no markdown fences, no commentary:

{
  "commodity": "<primary commodity affected, e.g. Graphite, Steel, Crude Oil>",
  "region": "<country or region causing the shock, e.g. China, Red Sea>",
  "event_type": "<export_ban | tariff | supply_disruption | price_surge | sanctions | natural_disaster | conflict | other>",
  "severity": "<high | medium | low>",
  "affected_commodities": ["<commodity1>", "<commodity2>"],
  "summary": "<one-line summary of the shock event>"
}

Rules:
- "affected_commodities" should include the primary commodity AND any
  closely related commodities that would also be impacted.
  For example, a Graphite ban also affects Lithium-ion batteries.
- If a headline is vague, make your best inference but keep severity = "medium".
- Return ONLY the JSON object.
"""


def parse_headline(headline: str) -> dict:
    """
    Parse a breaking news headline into a structured shock event.

    Returns:
        dict with keys: commodity, region, event_type, severity,
                        affected_commodities, summary
    """
    client = _get_client()

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"Headline: {headline}",
        config=types.GenerateContentConfig(
            system_instruction=HEADLINE_SYSTEM_PROMPT,
            temperature=0.1,
            max_output_tokens=1024,
        ),
    )

    text = response.text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1]
    if text.endswith("```"):
        text = text.rsplit("```", 1)[0]
    text = text.strip()

    return json.loads(text)
