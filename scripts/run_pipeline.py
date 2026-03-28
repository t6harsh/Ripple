"""
Pipeline Orchestrator
Run this script to process a folder of Annual Report PDFs end-to-end:

    python -m scripts.run_pipeline --pdf-dir backend/data/annual_reports

Steps:
  1.  Parse each PDF into pages
  2.  Send page chunks to Gemini for structured extraction
  3.  Ingest extracted data into Neo4j

Requires:
  • .env with GOOGLE_API_KEY and NEO4J_* credentials
  • Neo4j running with schema initialised (scripts/init_neo4j_schema.py)
"""

import argparse
import os
import glob

from backend.app.services.pdf_parser import extract_pages
from backend.app.services.llm_extractor import extract_from_pdf
from backend.app.services.graph_builder import ingest_all


def run(pdf_dir: str, chunk_size: int = 5):
    pdf_files = sorted(glob.glob(os.path.join(pdf_dir, "*.pdf")) + glob.glob(os.path.join(pdf_dir, "*.txt")))
    if not pdf_files:
        print(f"⚠️  No files found in {pdf_dir}")
        return

    print(f"📄 Found {len(pdf_files)} PDF(s) in {pdf_dir}\n")

    for pdf_path in pdf_files:
        filename = os.path.basename(pdf_path)
        doc_name = filename.replace(".pdf", "").replace("_", " ")
        print(f"─── Processing: {filename} ───")

        # Step 1 – Parse
        pages = extract_pages(pdf_path)
        print(f"   📖 {len(pages)} pages extracted")

        # Step 2 – LLM extraction
        extractions = extract_from_pdf(pages, doc_name, chunk_size)
        print(f"   🤖 {len(extractions)} chunk(s) extracted")

        # Step 3 – Neo4j ingestion
        ingest_all(extractions, doc_name)
        print(f"   ✅ Ingested into graph\n")

    print("🎉 Pipeline complete.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ripple PDF → Graph Pipeline")
    parser.add_argument(
        "--pdf-dir",
        default="backend/data/annual_reports",
        help="Directory containing annual report PDFs",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=5,
        help="Number of pages per LLM call",
    )
    args = parser.parse_args()
    run(args.pdf_dir, args.chunk_size)
