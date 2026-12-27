import argparse
import json
import os
import time
import numpy as np
import psutil
import requests

OLLAMA_URL = "http://localhost:11434"
DEFAULT_LLM = "llama3.2:3b"
INDEX_VECS = os.path.join("data", "index_embeddings.npy")
INDEX_META = os.path.join("data", "index_meta.json")

SYSTEM_PROMPT = (
    "You are a strict document question-answering assistant. "
    "Answer ONLY using facts explicitly stated in the provided Context Passages. "
    "Cite the exact PDF page number in brackets like [Page 12] after each key fact. "
    "If the context does not contain the answer, respond exactly with: "
    "'I cannot find this in the provided document.' "
    "Do not guess or use outside knowledge."
)


def load_index() -> tuple[np.ndarray, list[dict], dict]:
    if not os.path.exists(INDEX_VECS) or not os.path.exists(INDEX_META):
        raise FileNotFoundError(
            "Index not found. Run `python ingest.py` first."
        )
    embeddings = np.load(INDEX_VECS)
    with open(INDEX_META, "r", encoding="utf-8") as f:
        meta = json.load(f)
    return embeddings, meta["chunks"], meta["config"]


def embed_query(question: str, embed_model: str) -> np.ndarray:
    prefix = "search_query: " if "nomic" in embed_model.lower() else ""
    resp = requests.post(
        f"{OLLAMA_URL}/api/embed",
        json={"model": embed_model, "input": [f"{prefix}{question}"]},
        timeout=60,
    )
    resp.raise_for_status()
    vec = np.array(resp.json()["embeddings"][0], dtype=np.float32)
    norm = np.linalg.norm(vec)
    return vec / norm if norm > 0 else vec


def retrieve(
    question: str,
    embeddings: np.ndarray,
    chunks: list[dict],
    embed_model: str,
    top_k: int,
) -> list[dict]:
    q_vec = embed_query(question, embed_model)
    # Embeddings are L2-normalized, so dot product == cosine similarity
    scores = embeddings @ q_vec
    top_indices = np.argsort(scores)[::-1][:top_k]
    results = []
    for idx in top_indices:
        item = dict(chunks[int(idx)])
        item["score"] = float(scores[int(idx)])
        results.append(item)
    return results


def get_ollama_memory() -> dict:
    """Query Ollama /api/ps to see actual RAM/VRAM occupied by loaded models."""
    try:
        resp = requests.get(f"{OLLAMA_URL}/api/ps", timeout=10)
        resp.raise_for_status()
        out = {}
        for m in resp.json().get("models", []):
            out[m.get("name", "unknown")] = {
                "total_mb": round(m.get("size", 0) / (1024 * 1024), 1),
                "vram_mb": round(m.get("size_vram", 0) / (1024 * 1024), 1),
            }
        return out
    except Exception:
        return {}


def answer_question(
    question: str,
    embeddings: np.ndarray,
    chunks: list[dict],
    embed_model: str,
    llm_model: str,
    top_k: int = 4,
    no_think: bool = False,
) -> dict:
    t0 = time.perf_counter()
    sources = retrieve(question, embeddings, chunks, embed_model, top_k)

    context_blocks = [
        f"[Passage {i + 1} | PDF Page {s['page']} | sim={s['score']:.3f}]\n{s['text']}"
        for i, s in enumerate(sources)
    ]
    user_prompt = (
        "Context Passages:\n\n"
        + "\n\n".join(context_blocks)
        + f"\n\nQuestion: {question}\nAnswer concisely using only the passages above."
    )

    payload = {
        "model": llm_model,
        "stream": False,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "options": {
            "temperature": 0.1,
            "num_ctx": 4096,
        },
    }
    if no_think:
        payload["think"] = False

    resp = requests.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=180)
    resp.raise_for_status()
    answer = resp.json()["message"]["content"].strip()
    elapsed = round(time.perf_counter() - t0, 2)

    py_ram_mb = round(psutil.Process(os.getpid()).memory_info().rss / (1024 * 1024), 1)
    ollama_mem = get_ollama_memory()

    return {
        "question": question,
        "answer": answer,
        "sources": sources,
        "latency_s": elapsed,
        "python_ram_mb": py_ram_mb,
        "ollama_memory": ollama_mem,
    }


def print_result(res: dict) -> None:
    print("\n--- ANSWER ---")
    print(res["answer"])
    print("\n--- SOURCES USED ---")
    for i, s in enumerate(res["sources"], start=1):
        snippet = s["text"][:220] + ("..." if len(s["text"]) > 220 else "")
        print(f"{i}. PDF Page {s['page']} (score={s['score']:.3f}): {snippet}")
    print("\n--- METRICS ---")
    print(f"Latency: {res['latency_s']}s | Python RAM: {res['python_ram_mb']} MB")
    for name, mem in res["ollama_memory"].items():
        print(f"Ollama [{name}]: {mem['total_mb']} MB total ({mem['vram_mb']} MB VRAM)")
    print()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ask questions over the indexed PDF.")
    parser.add_argument("question", nargs="?", help="Single question to ask")
    parser.add_argument("--model", default=DEFAULT_LLM, help="Local Ollama LLM")
    parser.add_argument("--top-k", type=int, default=4, help="Chunks to retrieve")
    parser.add_argument(
        "--no-think",
        action="store_true",
        help="Send think=false (useful if testing Qwen 3.5 2B)",
    )
    args = parser.parse_args()

    vecs, all_chunks, config = load_index()
    embed_model = config["embed_model"]
    print(
        f"Loaded {config['num_chunks']} chunks from {config['total_pages']} pages "
        f"(chunk_size={config['chunk_size']}, overlap={config['overlap']}, llm={args.model})"
    )

    if args.question:
        result = answer_question(
            args.question, vecs, all_chunks, embed_model, args.model, args.top_k, args.no_think
        )
        print_result(result)
    else:
        print("Interactive mode. Type 'exit' to quit.\n")
        while True:
            q = input("Question: ").strip()
            if q.lower() in {"exit", "quit"}:
                break
            if not q:
                continue
            result = answer_question(
                q, vecs, all_chunks, embed_model, args.model, args.top_k, args.no_think
            )
            print_result(result)