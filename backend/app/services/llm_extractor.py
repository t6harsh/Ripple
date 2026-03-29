"""
LLM Extractor – sends PDF chunks to Google Gemini and extracts
structured supply-chain attributes for graph construction.

Attributes extracted per company:
  • Raw material dependencies (commodity, % of cost)
  • Supplier names and countries
  • Hedging policies (forward contracts, inventory buffers)
  • Inventory months on hand
  • Source page number for every claim
"""

import json
from typing import List

from google import genai
from google.genai import types

from backend.app.config import settings

# ── Gemini client ────────────────────────────
_client = None


def _get_client():
    global _client
    if _client is None:
        _client = genai.Client(api_key=settings.GOOGLE_API_KEY)
    return _client


# ── Extraction prompt ────────────────────────

SYSTEM_PROMPT = """\
You are a financial-data extraction engine.
You will be given pages from an Indian company's Annual Report.

Extract the following structured information and return ONLY valid JSON – no markdown fences, no commentary.

{
  "company_name": "<full legal name>",
  "ticker": "<BSE/NSE ticker if mentioned, else null>",
  "sector": "<industry sector>",
  "raw_materials": [
    {
      "commodity": "<material name>",
      "category": "<mineral | metal | chemical | polymer | energy | other>",
      "dependency_pct": <percentage of total raw-material cost, null if unknown>,
      "source_page": <page number where this was found>
    }
  ],
  "suppliers": [
    {
      "name": "<supplier name>",
      "country": "<country of origin>",
      "commodities_supplied": ["<commodity1>", "<commodity2>"],
      "source_page": <page number>
    }
  ],
  "hedging_policies": [
    {
      "type": "<forward_contract | inventory_buffer | dual_sourcing | vertical_integration | none>",
      "description": "<brief description from the report>",
      "commodity_covered": "<which commodity this hedge covers>",
      "source_page": <page number>
    }
  ],
  "inventory_months": <estimated months of key raw-material inventory, null if not disclosed>,
  "inventory_source_page": <page number, null if not found>
}

Rules:
- Only extract facts explicitly stated in the text. Do NOT infer or guess.
- Every fact must have a source_page citation.
- If a field cannot be determined, set it to null or an empty array.
- Return ONLY the JSON object.
"""


def extract_from_chunk(
    chunk_text: str,
    document_name: str,
) -> dict:
    """
    Send a chunk of annual-report text to Gemini and get structured extraction.

    Args:
        chunk_text: Text with page markers (output of pdf_parser.chunk_pages).
        document_name: E.g. "Tata Motors FY24 Annual Report".

    Returns:
        Parsed JSON dict with extracted attributes.
    """
    client = _get_client()

    user_prompt = (
        f"Document: {document_name}\n\n"
        f"--- BEGIN PAGES ---\n{chunk_text}\n--- END PAGES ---\n\n"
        "Extract the structured supply-chain data as specified."
    )

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite-preview",
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.1,
            max_output_tokens=4096,
        ),
    )

    text = response.text.strip()
    # Strip markdown fences if Gemini adds them despite instruction
    if text.startswith("```"):
        text = text.split("\n", 1)[1]
    if text.endswith("```"):
        text = text.rsplit("```", 1)[0]
    text = text.strip()

    return json.loads(text)


def extract_from_pdf(
    pages: list,
    document_name: str,
    chunk_size: int = 5,
) -> List[dict]:
    """
    Run extraction on all page chunks of a PDF.

    Args:
        pages: Output from pdf_parser.extract_pages().
        document_name: Friendly document label.
        chunk_size: Pages per LLM call.

    Returns:
        List of extraction dicts (one per chunk).
    """
    from backend.app.services.pdf_parser import chunk_pages

    chunks = chunk_pages(pages, chunk_size)
    results = []
    for chunk in chunks:
        try:
            extracted = extract_from_chunk(chunk["text"], document_name)
            results.append(extracted)
        except (json.JSONDecodeError, Exception) as exc:
            results.append({"error": str(exc), "chunk": chunk})
    return results
