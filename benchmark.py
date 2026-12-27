import argparse
import csv
import json
import os
import re
import statistics
import time
import psutil
import requests

from ask import OLLAMA_URL, SYSTEM_PROMPT, get_ollama_memory, load_index, retrieve

REFUSAL_PHRASE = "cannot find this in the provided document"


def extract_cited_pages(answer: str) -> list[int]:
    """Pull PDF page numbers referenced like [Page 15] or (Page 17)."""
    nums = re.findall(r"Page\s*(\d+)", answer, flags=re.IGNORECASE)
    return sorted({int(n) for n in nums})


def warm_up(embed_model: str, llm_model: str, embeddings, chunks, top_k: int) -> None:
    """Load both models into memory before timing the 25 test questions."""
    print(f"Warming up [{embed_model}] and [{llm_model}]...")
    retrieve("total credits", embeddings, chunks, embed_model, min(top_k, 1))
    requests.post(
        f"{OLLAMA_URL}/api/chat",
        json={
            "model": llm_model,
            "stream": False,
            "keep_alive": "15m",
            "messages": [{"role": "user", "content": "Reply with OK."}],
            "options": {"num_predict": 5, "num_ctx": 4096},
        },
        timeout=180,
    ).raise_for_status()
    print("Warm-up complete.\n")


def run_single(
    item: dict,
    embeddings,
    chunks: list[dict],
    embed_model: str,
    llm_model: str,
    top_k: int,
    no_think: bool,
) -> dict:
    t0 = time.perf_counter()
    sources = retrieve(item["question"], embeddings, chunks, embed_model, top_k)

    context_blocks = [
        f"[Passage {i + 1} | PDF Page {s['page']} | sim={s['score']:.3f}]\n{s['text']}"
        for i, s in enumerate(sources)
    ]
    user_prompt = (
        "Context Passages:\n\n"
        + "\n\n".join(context_blocks)
        + f"\n\nQuestion: {item['question']}\nAnswer concisely using only the passages above."
    )

    payload = {
        "model": llm_model,
        "stream": False,
        "keep_alive": "15m",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "options": {"temperature": 0.1, "num_ctx": 4096},
    }
    if no_think:
        payload["think"] = False

    resp = requests.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=180)
    resp.raise_for_status()
    data = resp.json()
    answer = data["message"]["content"].strip()
    wall_s = round(time.perf_counter() - t0, 2)

    load_s = round(data.get("load_duration", 0) / 1e9, 3)
    eval_ns = data.get("eval_duration", 0)
    eval_count = data.get("eval_count", 0)
    tok_per_s = round(eval_count / (eval_ns / 1e9), 1) if eval_count and eval_ns else 0.0

    py_ram_mb = round(psutil.Process(os.getpid()).memory_info().rss / (1024 * 1024), 1)
    ollama_mem = get_ollama_memory()
    ollama_total_mb = round(sum(m["total_mb"] for m in ollama_mem.values()), 1)
    ollama_vram_mb = round(sum(m["vram_mb"] for m in ollama_mem.values()), 1)

    retrieved_pages = sorted({s["page"] for s in sources})
    cited_pages = extract_cited_pages(answer)
    expected_pages = item.get("expected_pages", [])

    if item["category"] == "unanswerable":
        retrieval_hit = "N/A"
        refused = "YES" if REFUSAL_PHRASE in answer.lower() else "NO"
    else:
        retrieval_hit = (
            "YES" if any(p in retrieved_pages for p in expected_pages) else "NO"
        )
        refused = "YES" if REFUSAL_PHRASE in answer.lower() else "NO"

    return {
        "id": item["id"],
        "category": item["category"],
        "question": item["question"],
        "expected_answer": item["expected_answer"],
        "expected_pages": ",".join(str(p) for p in expected_pages),
        "model_answer": answer,
        "cited_pages": ",".join(str(p) for p in cited_pages),
        "retrieved_pages": ",".join(str(p) for p in retrieved_pages),
        "top_sim_score": round(sources[0]["score"], 3) if sources else 0.0,
        "retrieval_hit": retrieval_hit,
        "refused_flag": refused,
        "wall_latency_s": wall_s,
        "ollama_load_s": load_s,
        "eval_tokens": eval_count,
        "tok_per_s": tok_per_s,
        "python_ram_mb": py_ram_mb,
        "ollama_total_mb": ollama_total_mb,
        "ollama_vram_mb": ollama_vram_mb,
        "manual_correct_0_1": "",
        "manual_hallucinated_0_1": "",
        "notes": "",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run 25-question RAG benchmark.")
    parser.add_argument("--label", default="baseline", help="Run label (e.g. baseline, chunk450)")
    parser.add_argument("--questions", default="questions.json")
    parser.add_argument("--model", default="llama3.2:3b")
    parser.add_argument("--top-k", type=int, default=4)
    parser.add_argument("--out", default="results_baseline.csv")
    parser.add_argument("--no-think", action="store_true")
    args = parser.parse_args()

    embeddings, chunks, config = load_index()
    embed_model = config["embed_model"]

    with open(args.questions, "r", encoding="utf-8") as f:
        questions = json.load(f)

    print(
        f"Run [{args.label}] | llm={args.model} | chunk_size={config['chunk_size']} "
        f"| overlap={config['overlap']} | num_chunks={config['num_chunks']} | top_k={args.top_k}"
    )
    warm_up(embed_model, args.model, embeddings, chunks, args.top_k)

    rows = []
    for idx, item in enumerate(questions, start=1):
        row = run_single(
            item, embeddings, chunks, embed_model, args.model, args.top_k, args.no_think
        )
        row["run_label"] = args.label
        row["llm_model"] = args.model
        row["chunk_size"] = config["chunk_size"]
        row["top_k"] = args.top_k
        rows.append(row)
        print(
            f"[{idx:02d}/{len(questions)}] {item['category']:<12} | "
            f"{row['wall_latency_s']:>5.2f}s | hit={row['retrieval_hit']:<3} | "
            f"refused={row['refused_flag']:<3} | Q: {item['question'][:55]}"
        )

    fieldnames = [
        "run_label", "llm_model", "chunk_size", "top_k", "id", "category",
        "question", "expected_answer", "expected_pages", "model_answer",
        "cited_pages", "retrieved_pages", "top_sim_score", "retrieval_hit",
        "refused_flag", "wall_latency_s", "ollama_load_s", "eval_tokens",
        "tok_per_s", "python_ram_mb", "ollama_total_mb", "ollama_vram_mb",
        "manual_correct_0_1", "manual_hallucinated_0_1", "notes",
    ]
    with open(args.out, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    ans_rows = [r for r in rows if r["category"] != "unanswerable"]
    un_rows = [r for r in rows if r["category"] == "unanswerable"]
    avg_lat = statistics.mean(r["wall_latency_s"] for r in rows)
    avg_load = statistics.mean(r["ollama_load_s"] for r in rows)
    avg_tok_s = statistics.mean(r["tok_per_s"] for r in rows)
    peak_py_ram = max(r["python_ram_mb"] for r in rows)
    peak_vram = max(r["ollama_vram_mb"] for r in rows)
    ret_hits = sum(1 for r in ans_rows if r["retrieval_hit"] == "YES")
    un_refusals = sum(1 for r in un_rows if r["refused_flag"] == "YES")

    print("\n=== BENCHMARK SUMMARY ===")
    print(f"Saved detailed results -> {args.out}")
    print(f"Avg wall latency      : {avg_lat:.2f}s (avg load_duration: {avg_load:.3f}s)")
    print(f"Avg generation speed  : {avg_tok_s:.1f} tok/s")
    print(f"Peak Python RAM       : {peak_py_ram:.1f} MB | Peak Ollama VRAM: {peak_vram:.1f} MB")
    print(f"Retrieval hit rate    : {ret_hits}/{len(ans_rows)} answerable questions")
    print(f"Unanswerable refusals : {un_refusals}/{len(un_rows)} exact phrase matches (review CSV for soft refusals)")
    print("Next: fill in manual_correct_0_1 and manual_hallucinated_0_1 honestly in Excel/Sheets.")


if __name__ == "__main__":
    main()