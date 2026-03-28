"""
PDF Parser – extracts text from Annual Report PDFs page-by-page.
Each page is returned with its page number for citation tracking.
"""

import os
from typing import List, Tuple

import pdfplumber


def extract_pages(pdf_path: str) -> List[Tuple[int, str]]:
    """
    Extract text from every page of a PDF.

    Returns:
        List of (page_number, page_text) tuples.
        page_number is 1-indexed to match citation conventions.
    """
    if not os.path.isfile(pdf_path):
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    pages: List[Tuple[int, str]] = []
    
    if pdf_path.endswith('.txt'):
        with open(pdf_path, 'r', encoding='utf-8') as f:
            content = f.read()
            # For simplicity, treat the whole txt file as Page 1 or split by some delimiter
            pages.append((1, content.strip()))
        return pages

    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text() or ""
            pages.append((i + 1, text.strip()))
    return pages


def extract_text(pdf_path: str) -> str:
    """Return the full text of a PDF concatenated with page markers."""
    pages = extract_pages(pdf_path)
    sections = []
    for page_num, text in pages:
        if text:
            sections.append(f"--- PAGE {page_num} ---\n{text}")
    return "\n\n".join(sections)


def chunk_pages(pages: List[Tuple[int, str]], chunk_size: int = 5) -> List[dict]:
    """
    Group consecutive pages into chunks for LLM context windows.

    Returns:
        List of dicts: { "start_page": int, "end_page": int, "text": str }
    """
    chunks = []
    for i in range(0, len(pages), chunk_size):
        batch = pages[i : i + chunk_size]
        combined_text = "\n\n".join(
            f"--- PAGE {pn} ---\n{txt}" for pn, txt in batch if txt
        )
        if combined_text:
            chunks.append({
                "start_page": batch[0][0],
                "end_page": batch[-1][0],
                "text": combined_text,
            })
    return chunks
