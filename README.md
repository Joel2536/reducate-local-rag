# Local Under-4B RAG Assistant & Private University Prospect Scoring

Submission for the AI & Data Science internship assignment by **Joel Davi** (B.Sc. Hons. Computational Physics, MIT World Peace University, Pune).

This repository contains:
1. **Parts A & B:** A lightweight, reproducible, 100% local RAG pipeline over the 157-page *AICTE Model Curriculum for UG Degree Course in CSE (Artificial Intelligence and Data Science)*, evaluated on 25 grounded test questions (Baseline vs. Chunk-Size 450 experiment).
2. **Part C:** A transparent, rule-based Python scoring model ranking **25 Indian private universities** for Reducate.ai / CodingPro campus expansion using public **NIRF 2025** and **NAAC** records while excluding all 11 existing partner universities.

---

## Hardware & Local Models (Strict `< 4B` Compliance)

- **Machine:** Lenovo Legion Slim 7, Windows, Python 3.13, local Ollama server
- **Embedding model:** `nomic-embed-text:latest` (~137M params, 274 MB on disk, `308.7 MB` VRAM loaded)
- **Generation model:** `llama3.2:3b` (3.21B params, 2.0 GB on disk, `2,436.4 MB` VRAM loaded)
- **Combined VRAM (`ollama ps` / `/api/ps`):** `2,745.1 MB` (~2.68 GiB), `100% GPU`
- **Note:** Another model (`qwen3.5:9b`) exists on disk from prior local testing, so `ollama ps` was used to verify that only `nomic-embed-text:latest` and `llama3.2:3b` were loaded during all indexing, querying, and benchmark runs.

---

## Quick Start (Reproduce Parts A, B & C)

```bash
git clone [https://github.com/Joel2536/reducate-local-rag.git](https://github.com/Joel2536/reducate-local-rag.git)
cd reducate-local-rag
python -m pip install -r requirements.txt

# Pull strictly < 4B models
ollama pull nomic-embed-text
ollama pull llama3.2:3b

# Place the 157-page AICTE PDF at data/aicte_ai_ds.pdf (local only — add before running ingest.py)
python ingest.py --chunk-size 900 --overlap 150

# Run a live query
python ask.py "How many total credits are required for this B.Tech degree?"

# Run the 25-question benchmark
python benchmark.py --label baseline_chunk900 --out results_baseline.csv

# Experiment 2: change chunk size only (900 -> 450, ~17% overlap preserved)
python ingest.py --chunk-size 450 --overlap 75
python benchmark.py --label exp_chunk450 --out results_chunk450.csv

# Part C: score 25 private universities -> universities_scored.csv
python score_universities.py
```

---

## Source Document Note

- **File:** `data/aicte_ai_ds.pdf` (157 pages, 1,869,254 bytes, 163 total credits)
- **Page-number offset:** PDF page numbers run **+1 ahead** of printed footer numbers (e.g., PDF Page 15 = printed page 14). All citations in `questions.json` and `ask.py` use 1-indexed **PDF page numbers**.
- **Built-in PDF quirks used in hard test questions:** Program Core header says `55` credits (PDF p. 17) while the table total and summary equal `54` (PDF pp. 15, 18); `EEC202` uses an even suffix in odd Semester III (PDF p. 19); summary table omits `AU101 Sports and Yoga` from Audit Courses (PDF pp. 15 vs. 20).

---

## Cold vs. Warm Startup Performance

| Mode | Query | Latency | Python RAM | Ollama VRAM |
| :--- | :--- | :---: | :---: | :---: |
| Cold first query (`ask.py`) | Total B.Tech credits | `114.45s` | `52.6 MB` | `2,745.1 MB` |
| Warm follow-up (`ask.py`) | Basic Science courses/credits | `18.91s` (~6.1× faster) | `52.2 MB` | `2,745.1 MB` |
| Pinned benchmark (`keep_alive="15m"`) | 25-question mean (baseline) | `5.12s` (`0.009s` load) | `53.5 MB` peak | `2,745.1 MB` |

*(Optimization note: Even short refusal responses floored at `4.58s–4.78s`. On Windows, `http://localhost:11434` likely incurs an IPv6-to-IPv4 fallback delay per HTTP call; switching `OLLAMA_URL` to `http://127.0.0.1:11434` is an easy next optimization.)*

---

## Part B Benchmark: Baseline vs. Chunk Size 450

Same 25 questions (`10` easy, `10` hard, `5` unanswerable), same model (`llama3.2:3b`), same `top_k=4`, same system prompt. All 5 unanswerable keywords (`salary`, `cgpa`, `nvidia`, `stipend`, `75%`, plus context-checked `tuition`→"intuition", `hostel`, `attendance`, `gpu`) were verified absent from all 157 pages.

| Metric | Baseline (`900` / `150`) | Experiment 2 (`450` / `75`) | Change |
| :--- | :---: | :---: | :--- |
| Total chunks indexed | `411` | `743` | `+332 (+80.8%)` |
| Retrieval hit rate (20 answerable) | `18/20 (90.0%)` | **`19/20 (95.0%)`** | `+1 (+5.0 pts)` |
| Factual accuracy (all 25) | `15/25 (60.0%)` | **`16/25 (64.0%)`** | `+1 (+4.0 pts)` |
| Answerable accuracy (20) | `10/20 (50.0%)` | **`11/20 (55.0%)`** | `+1 (+5.0 pts)` |
| Strict citation-aware accuracy\* | `14/25 (56.0%)` | **`15/25 (60.0%)`** | `+1 (+4.0 pts)` |
| Hallucination rate (all 25) | **`6/25 (24.0%)`** | `7/25 (28.0%)` | `+1 worse` |
| Easy-question hallucinations (10) | **`0/10`** | `1/10 (E07)` | `+1 worse` |
| Unanswerable refusals (5) | `5/5 (100%)` | `5/5 (100%)` | Same |
| Answerable refusals (20) | `2/20 (E08, E09)` | `2/20 (E08, H09)` | Swapped `E09`→`H09` |
| Missing inline `[Page X]` (of 18) | `7` | **`6`** | `-1` |
| Metadata leaks (`\| sim=...`) | **`1 (H09)`** | `2 (E07, E09)` | `+1 worse` |
| Avg wall latency (`load_duration`) | **`5.12s`** (`0.009s`) | `5.95s` (`0.010s`)\*\* | `+0.83s` |
| Avg generation speed | **`98.9 tok/s`** | `97.9 tok/s` | `-1.0 tok/s` |
| Peak Python RAM / Ollama VRAM | **`53.5 MB`** / `2,745.1 MB` | `55.2 MB` / `2,745.1 MB` | `+1.7 MB` |

*\*Strict grading penalizes Baseline `E03` for citing unretrieved `[Page 2]` (Experiment 2 fixed it to `[Page 7]`). Baseline `E04` citing `[Page 147]` was manually verified valid (Appendix II repeats the 49th meeting date).*
*\*\*Two outliers (`E02`: `14.53s` / 29 tok; `E08`: `16.73s` / 10 tok; both `0.009s` load) skewed Experiment 2's mean; the other 23 queries averaged `5.11s`.*

**Decision:** Keep `chunk_size=900, overlap=150` as the demo default — halving chunks improved retrieval hit rate (`90%→95%`) and fixed `E09`, `H01`, and `H02`, but fragmented context enough to introduce a brand-new easy hallucination (`E07`: `18` OE courses instead of `5`) and broke `H09`.

### 3 Worst Failures (Confirmed Across Both Runs)
1. **`H06` — Course-code retrieval miss + invented formula:** Dense embeddings missed PDF pp. 15, 17, 18 in both runs. Baseline fabricated `T=0` and calculated `÷ 0.5 = 12 credits`; Chunk 450 invented `(L * T) + (P * 0.5) = 1.5`. *Fix:* Hybrid BM25 + dense search and Python calculation tools.
2. **`H03` — Cross-table leakage + broken arithmetic:** Both runs dragged Engineering Science's `22` credits into the Program Core (`55` vs. `54`) discrepancy question; Chunk 450 fabricated an 8-course sum (`24`) labeled as 16 courses. *Fix:* Markdown/JSON table extraction (`pdfplumber`/`pymupdf`) with section headers prepended to every chunk.
3. **`H05` — Rule/parity logic collapse despite full retrieval:** With pp. 15, 16, and 19 retrieved, Baseline called Roman numeral `V` even and Chunk 450 called `ES203` even. *Fix:* Deterministic code checks for structured rule audits.

*(Additional observation: `E08` retrieved the Table of Contents under `chunk_size=450` yet still refused because plain-text PDF extraction flattens the grid layout.)*

---

## Part C: 25 Indian Private Universities Scoring Model

- **Data baseline:** **NIRF 2025** rankings (latest official release; NIRF 2026 remained pending as of late December 2026) and **NAAC valid-accreditation records** (August 14, 2025 file).
- **Existing partners excluded (11 total across 6 states):** CodingPro partners (`JG University`, `Jaipur National University`, `SAM Global University`, `Jagadguru Kripalu University`, `NIILM University`, `Sanskriti University`, `Bhagwan Mahavir University`, `Rai University`, `Vidhyadeep University`, `Madhav University`) and Reducate.ai partner (`Gandhinagar University`).
- **Weights (100 pts):** NIRF Elevation Headroom (`30`) · NAAC Urgency & Headroom (`25`) · State Whitespace (`20`) · Engineering Credibility (`15`) · Governance Agility (`10`).
- **Scope:** 25 universities (`17` State Private, `8` Deemed-to-be) across `11` states. Full breakdown in `universities_scored.csv`.

**Top 5 Targets:**
1. **UPES Dehradun** (Uttarakhand, State Private) — **99/100** | NIRF Univ `#45`, Engg `#43`, NAAC `A` (3.02, Mar 2021 renewal cliff)
2. **Chitkara University** (Punjab, State Private) — **97/100** | NIRF Univ `#78`, Engg `#89`, NAAC `A+` (3.26, Sep 2021 renewal)
3. **Graphic Era (Deemed)** (Uttarakhand, Deemed) — **91/100** | NIRF Univ `#48`, Engg `#52`, NAAC `A+` (3.29, Aug 2022)
4. **MIT World Peace University (MIT-WPU)** (Maharashtra, State Private) — **88/100** *(tied)* | Univ `151–200`, Engg `101–150`, NAAC pending *(disclosure: author's home university; ranked strictly by script)*
5. **Anurag University** (Telangana, State Private) — **88/100** *(tied)* | Univ `151–200`, Engg `101–150`, NAAC pending (`Mahindra University` tied #6 at `88`)

**Sensitivity check (penalizing missing NAAC):** Top 3 stay identical (`UPES 99`, `Chitkara 97`, `Graphic Era 91`); `Chandigarh University (#4, 87)` and `LPU (#5, 87)` enter the Top 5 (`Jain` is also tied at `87` at #6 by tie-breaker).

**Data caveats:** NAAC began transitioning toward Binary Accreditation in June 2024, so absent university entries do not prove non-accreditation. Sharda University's website cites `A+` while the Aug 2025 NAAC file lists `A (3.27)`; Anurag's Engineering school lists `A` while the university record is absent.

---

## Repository Structure

```text
reducate-local-rag/
├── ingest.py                  # PDF chunking + Ollama /api/embed indexer
├── ask.py                     # Retrieval, citation prompt, /api/chat + RAM/VRAM metrics
├── benchmark.py               # Automated 25-question evaluator -> CSV
├── score_universities.py      # Part C rubric + partner exclusion + sensitivity check
├── questions.json             # 25 verified QA pairs (10 easy, 10 hard, 5 unanswerable)
├── results_baseline.csv       # Baseline (900/150) benchmark export
├── results_chunk450.csv       # Experiment 2 (450/75) benchmark export
├── universities_scored.csv    # Part C ranked prospect list (25 universities)
├── requirements.txt           # pypdf, numpy, requests, psutil
└── data/
    └── aicte_ai_ds.pdf        # 157-page AICTE PDF (local only — not uploaded)
```
