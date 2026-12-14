# %% [markdown]
# # 01. Financial Document Ingestion & Chunking
# Loads SEC 10-K filings (JSON or PDF), splits them into overlapping chunks, and attaches citation metadata.

# %%
import json
import os
from pathlib import Path
from pypdf import PdfReader

RAW_DATA_PATH = Path("../data/raw/sample_10k_filings.json")
OUTPUT_PATH = Path("../artifacts/processed_chunks.json")
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

# %%
def chunk_text(text: str, chunk_size: int = 450, overlap: int = 80) -> list[str]:
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end = start + chunk_size
        chunks.append(" ".join(words[start:end]))
        start += max(1, chunk_size - overlap)
    return chunks

def load_pdf_filing(pdf_path: str, doc_id: str, company: str, filing_type: str = "10-K") -> list[dict]:
    """Optional loader for real SEC PDF filings."""
    reader = PdfReader(pdf_path)
    records = []
    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        if text.strip():
            records.append({
                "doc_id": doc_id,
                "company": company,
                "filing_type": filing_type,
                "fiscal_year": "FY2024",
                "section": f"Page {page_num}",
                "text": text.strip()
            })
    return records

# %%
with open(RAW_DATA_PATH, "r", encoding="utf-8") as f:
    raw_docs = json.load(f)

processed_chunks = []
for idx, doc in enumerate(raw_docs):
    text_chunks = chunk_text(doc["text"], chunk_size=120, overlap=25)
    for c_idx, chunk in enumerate(text_chunks):
        chunk_id = f"{doc['doc_id']}_S{idx}_C{c_idx}"
        processed_chunks.append({
            "chunk_id": chunk_id,
            "doc_id": doc["doc_id"],
            "company": doc["company"],
            "filing_type": doc["filing_type"],
            "fiscal_year": doc["fiscal_year"],
            "section": doc["section"],
            "citation": f"[{doc['doc_id']} | {doc['section']}]",
            "text": chunk
        })

with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(processed_chunks, f, indent=2)

print(f"Processed {len(processed_chunks)} chunks -> saved to {OUTPUT_PATH}")
processed_chunks[0]