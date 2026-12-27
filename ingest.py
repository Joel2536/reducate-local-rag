import argparse
import json
import os
import time
import numpy as np
import requests
from pypdf import PdfReader

OLLAMA_URL = "http://localhost:11434"
DEFAULT_PDF = os.path.join("data", "aicte_ai_ds.pdf")
DEFAULT_EMBED_MODEL = "nomic-embed-text"
INDEX_VECS = os.path.join("data", "index_embeddings.npy")
INDEX_META = os.path.join("data", "index_meta.json")


def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Collapse whitespace and split one page's text into overlapping chunks."""
    clean = " ".join(text.split())
    if not clean:
        return []
    chunks = []
    step = max(chunk_size - overlap, 1)
    for start in range(0, len(clean), step):
        piece = clean[start : start + chunk_size].strip()
        if len(piece) >= 40:  # skip stray page numbers or tiny headers
            chunks.append(piece)
        if start + chunk_size >= len(clean):
            break
    return chunks


def embed_batch(texts: list[str], model: str) -> np.ndarray:
    """Call local Ollama /api/embed and L2-normalize vectors for fast cosine search."""
    resp = requests.post(
        f"{OLLAMA_URL}/api/embed",
        json={"model": model, "input": texts},
        timeout=120,
    )
    resp.raise_for_status()
    vecs = np.array(resp.json()["embeddings"], dtype=np.float32)
    norms = np.linalg.norm(vecs, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return vecs / norms


def build_index(
    pdf_path: str,
    chunk_size: int,
    overlap: int,
    embed_model: str,
    batch_size: int = 32,
) -> None:
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    print(f"Reading PDF: {pdf_path}")
    reader = PdfReader(pdf_path)
    total_pages = len(reader.pages)
    if total_pages < 40:
        print(f"Warning: PDF has {total_pages} pages (assignment requires >= 40).")

    records = []
    for idx, page in enumerate(reader.pages):
        page_num = idx + 1  # 1-indexed PDF page number
        raw_text = page.extract_text() or ""
        for chunk in chunk_text(raw_text, chunk_size, overlap):
            records.append(
                {
                    "chunk_id": len(records),
                    "page": page_num,
                    "text": chunk,
                }
            )

    if not records:
        raise RuntimeError(
            "No text extracted from PDF. Make sure it is not a scanned image PDF."
        )

    print(
        f"Extracted {len(records)} chunks from {total_pages} pages "
        f"(chunk_size={chunk_size}, overlap={overlap})."
    )

    # nomic-embed-text v1.5 performs better with search_document/search_query prefixes
    use_prefix = "nomic" in embed_model.lower()
    prefix = "search_document: " if use_prefix else ""

    t0 = time.perf_counter()
    all_vecs = []
    for start in range(0, len(records), batch_size):
        batch = records[start : start + batch_size]
        texts = [f"{prefix}{r['text']}" for r in batch]
        vecs = embed_batch(texts, embed_model)
        all_vecs.append(vecs)
        done = min(start + batch_size, len(records))
        print(f"Embedded {done}/{len(records)} chunks...")

    embeddings = np.vstack(all_vecs)
    os.makedirs("data", exist_ok=True)
    np.save(INDEX_VECS, embeddings)

    meta = {
        "config": {
            "pdf_path": pdf_path,
            "total_pages": total_pages,
            "chunk_size": chunk_size,
            "overlap": overlap,
            "embed_model": embed_model,
            "num_chunks": len(records),
            "ingest_seconds": round(time.perf_counter() - t0, 2),
        },
        "chunks": records,
    }
    with open(INDEX_META, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    print(
        f"Saved index ({embeddings.shape[0]} vectors x {embeddings.shape[1]} dims) "
        f"in {meta['config']['ingest_seconds']}s -> {INDEX_VECS}, {INDEX_META}"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Index a PDF locally using Ollama.")
    parser.add_argument("--pdf", default=DEFAULT_PDF, help="Path to PDF file")
    parser.add_argument("--chunk-size", type=int, default=900, help="Chars per chunk")
    parser.add_argument("--overlap", type=int, default=150, help="Overlap chars")
    parser.add_argument("--embed-model", default=DEFAULT_EMBED_MODEL)
    args = parser.parse_args()

    build_index(args.pdf, args.chunk_size, args.overlap, args.embed_model)