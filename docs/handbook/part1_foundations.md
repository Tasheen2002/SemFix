# SemFix Research Handbook, Part 1: Foundations, Overview and Environment

> **What this is.** A restructured version of the Research Workflow handbook, written as project documentation for *Fixing Semantic Breakages in Java Dependency Updates* (BUMP benchmark). It keeps the handbook's phases but follows what this repository actually does. Where the handbook and our implementation differ, this document says so and gives the reason (details: [../workflow_alignment.md](../workflow_alignment.md)).
>
> **Parts.** 1 Foundations and environment (this file) · 2 Reproduction, classification, fix mining · 3 Knowledge base and retrieval · 4 Harness and repair pipeline · 5 The 2×2 experiment and statistics · 6 Paper and artifact.
>
> **Reading cues.** **Bold** = the takeaway to remember. `> 🔶` = a decision or a warning. `[Verify]` = a fact that changes over time (model names, prices); check it before relying on it. Example outputs are **illustrative** unless a file path is named; never quote them as results.

---

## 1. The research in one paragraph

Java libraries sometimes change *how they behave* without changing *their method signatures*. The project still compiles, but its tests fail. **We build and evaluate a retrieval-augmented LLM repair pipeline for these silent ("semantic") breakages in BUMP's 188 `TEST_FAILURE` cases**, and we test whether retrieval (RAG) and iteration (retries with feedback) each help, using a 2×2 design.

**Where we are (as of 2026-11-26):**

| Stage | State | Evidence in the repo |
|---|---|---|
| Classification of 188 cases | Done (v1.0 frozen): 56 behavioral, 132 non-behavioral | `results/classification_v1.0/` |
| Reference fixes for the 56 | Done and frozen: 21 developer, 7 derived, 28 researcher-written | `fix_mining/fixes_v1.0/` |
| Repair checker (harness) | Done, v2.2: 56/56 reference fixes pass | `harness/` |
| Knowledge base + leakage gate | Done, frozen `kb-v1.0` | `kb/`, `tests/test_no_leakage.py` |
| Hybrid retrieval + relevance gate | Done (RRF, gate 0.5 / 50) | `kb/scripts/`, `kb/retrieval_evaluation_v2.json` |
| Repair pipeline (prompt, loop, providers) | Built, tested **without** an LLM | `pipeline/` |
| Agentic tools (READ_FILE), A–D presets, statistics | **Not built yet** (Phase 6 and 8) | n/a |
| Real LLM runs | **Not started** (needs your model, key, spending cap) | n/a |

---

## 2. Timeline, difficulty, resources and cost

> 🔶 Times assume about 25 focused hours per week. "Machine time" runs unattended. Prices are estimates **`[Verify]`** on the provider's page.

| Phase | What | Difficulty and why | Resources | Realistic time | Cost | 100% free route |
|---|---|---|---|---|---|---|
| 0 | Concepts and research questions | 🟢 Easy. The hard part is precise vocabulary (linkage vs. behavioral) | Reading only | 1 week | $0 | n/a |
| 1 | Environment | 🟡 Medium. Docker/WSL, long paths, line endings on Windows | 16 GB RAM, 60+ GB disk, steady internet | 1–2 days | $0 | Everything below is free except the LLM |
| 2 | Reproduce BUMP cases | 🟠 Hard (time). Large images, flaky tests, slow multi-module builds | 200+ GB downloaded in total, 15–45 h machine time | 1–2 weeks | $0 | Same |
| 3 | Classify (RQ1) | 🟠 Hard (judgement). Telling behavioral from environment failures in long logs | Rater time; a second rater is ideal | 1–2 weeks | $0 to a few dollars | Manual labelling |
| 4 | Fix mining and validation | 🔴 Hard. Replaying developer commits on old code, deriving fixes by hand | Docker, GitHub API | 2–3 weeks | $0 | Same |
| 5 | Knowledge base and retrieval | 🟡 Medium. Leakage control is the subtle part | CPU only, about 100 MB model | 3–5 days | $0 | Same |
| 6 | Harness and pipeline | 🔴 Hard. Docker patching, checker false positives | Docker | 1–2 weeks | $0 until an LLM is attached | Local Ollama model |
| 7 | Golden milestone and pilot | 🔴 Hard. First real end-to-end case | API key | 2–4 days | a few dollars | Ollama |
| 8 | 2×2 experiment, audit, statistics | 🔴 Hardest. About 56 cases × 4 conditions × 3 trials | 60–120 h machine time, 10–20 h audit | 1–2 weeks | see formula | Ollama with n = 1 pilot |
| 9 | Paper and artifact | 🟠 Hard (writing, honesty about limits) | n/a | 3–4 weeks | $0 | Overleaf free tier |

**Phase 8 cost formula.** `cost ≈ cases × trials × Σ_conditions(avg attempts) × (in_tokens × price_in + out_tokens × price_out)`.

For our design: 56 cases × 3 trials × (1 + 1 + ~3 + ~3) ≈ 1,340 attempts. At about 12k input and 1.5k output tokens per attempt that is roughly 16 M input and 2 M output tokens. Multiply by your model's price **`[Verify]`**.

> 🔶 **Why we chose Claude Sonnet 5.5 as the main model (decision pending your approval):** a retry loop multiplies cost, so the model must be cheap enough to afford about 1,340 attempts. Haiku 5.5 is the cheap cross-check. Opus 5.5 is kept for a small final confirmation only. Trade-off: a stronger model might raise the success rate, but at several times the cost.

---

## 3. Architecture overview (what feeds what)

```
BUMP benchmark (571 breaking updates; 188 TEST_FAILURE)
   │  Phase 2-3: reproduce, classify
   ▼
56 behavioral cases ──► Phase 4: reference fixes (frozen: fix_mining/fixes_v1.0)
   │                                │
   │                                ▼
   │                     Knowledge base kb-v1.0 (56 entries, frozen)
   │                                │  Phase 5: dense + BM25 → RRF → relevance gate → leakage filter
   ▼                                ▼
Repair pipeline: context → prompt → LLM → patch ──► Harness v2.2 (checks the patch in Docker)
   │                                                     │
   └──── retry with feedback (conditions C, D) ◄─────────┘
   ▼
2×2 experiment (A single · B single+RAG · C agentic · D agentic+RAG), n = 3 trials
   ▼
Blind audit → Cochran's Q, McNemar exact, Wilcoxon, Holm → paper
```

**Each output is the next step's input:** classification picks the 56 cases → fixes become both the checker's reference and the KB's content → the KB feeds retrieval → retrieval feeds the prompt → the harness judges the patch → the experiment aggregates the verdicts.

> 🔶 **Main difference from the handbook.** The handbook's default is an *external* knowledge base (Protocol 1: only non-BUMP sources). We use the *BUMP-internal* knowledge base (Protocol 2), because 28 of 56 cases have no developer fix to learn from and external fixes are scarce. Cost: leakage must be controlled at query time. We do that with three levels (L1 duplicates, **L2 same project-dependency, the primary level**, L3 same mechanism) and a 15-test gate that must pass before every experiment.

---

## 4. Phase 0: Concepts and research questions

### 4.0 Basic idea

A semantic breakage is a library update that **compiles but changes behavior**. Only tests notice it. That is why a repair tool that waits for compiler errors cannot help, and why a green test run after a patch only proves the patch is *plausible*, not *correct*.

### 4.1 Concepts you need (and nowhere else)

| Kind of breakage | Analogy | `mvn test-compile` | `mvn test` | Our label |
|---|---|---|---|---|
| Syntactic | The pod's shape changed; the machine rejects it | fails | n/a | out of scope (BUMP `COMPILATION_FAILURE`) |
| Runtime linkage | The pod fits, a part inside is missing (`NoSuchMethodError`) | passes | fails | non-behavioral (excluded) |
| **Semantic (behavioral)** | The pod fits, the coffee tastes different | passes | fails | **our target** |

```java
// Same signature in both versions. Only the behavior differs.
Doc d = mapper.readValue(hugeJson, Doc.class);
// old version: parses a very long string silently
// new version: throws StreamConstraintsException (new default limit)
// javac: BUILD SUCCESS.  mvn test: ERROR  -> a semantic breakage
```

**Our real example from the data:** Case 1 (SLF4J 2.0 ignores the legacy logging binding, so logging output goes to a no-op logger). We call this family `SLF4J2_IGNORES_LEGACY_BINDING`: 36 cases from 7 projects.

### 4.2 Research questions

| RQ | Question | Method | Where it is answered |
|---|---|---|---|
| RQ1 | How many of the 188 `TEST_FAILURE` cases are truly behavioral, and of what kind? | Triage + AI classification + human review + second AI review | Done: 56 / 188 |
| RQ2 | Does retrieval of past fixes improve repair? | B vs. A and D vs. C (paired) | Phase 8 |
| RQ3 | Does iteration with build/test feedback improve repair, and at what token cost? | C vs. A and D vs. B | Phase 8 |
| RQ4 | Which kinds of breakage are hardest, and why do repairs fail? | Per-mechanism heatmap, attempt outcomes, audit reason codes | Phase 8 |

> 🔶 **To do (handbook 0.3):** write one sentence predicting each RQ result, with the mechanism, and commit it **before** any real LLM run. This protects against after-the-fact storytelling. Not done yet.

### 4.3 End state of Phase 0

- [ ] `docs/` contains a problem statement and the four RQs with predictions, committed with a date.
- [x] RQ1 answered and frozen (classification v1.0).

---

## 5. Phase 1: Environment

### 5.1 Basic idea

**Docker reproduces each BUMP case exactly as it was frozen (JDK, Maven, offline cache); Python reproduces our analysis exactly (pinned packages).** Most "the code is broken" problems in week 6 are environment drift from week 1.

### 5.2 Prerequisites

Windows 11, administrator rights once, hardware virtualization enabled, at least 16 GB RAM (8 GB minimum, one container at a time), at least 60 GB free disk, a stable connection.

### 5.3 Steps

**1. Install the tools** (PowerShell as administrator). *Why `winget`:* scriptable and repeatable; the GUI installers do the same.

```powershell
wsl --install                                   # Linux kernel that Docker Desktop uses (reboot when asked)
winget install -e --id Docker.DockerDesktop
winget install -e --id Git.Git
winget install -e --id Python.Python.3.12       # 3.11 or 3.12 has the widest package support
winget install -e --id Microsoft.VisualStudioCode
```

**2. Configure Git for this project.** *Why each setting matters on Windows:*

```powershell
git config --system core.longpaths true         # BUMP/cloned repos have paths over 260 characters
git config --global user.name  "Your Name"
git config --global user.email "you@example.com"
```

> 🔶 **Do NOT set `core.autocrlf true` for this repository.** Our evidence files contain CRLF and LF lines that must stay byte-exact so the checksums stay valid. The repository's `.gitattributes` contains `* -text`, which turns line-ending conversion off. (The handbook suggests `autocrlf input`; we use `-text` instead for the checksum reason.)

**3. Create the Python environment** in the project root. *Why `--system-site-packages`:* it reuses the already-installed PyTorch, so we avoid a second 200 MB download.

```powershell
python -m venv --system-site-packages .venv
.\.venv\Scripts\Activate.ps1
# If scripts are blocked:  Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements.txt                 # human-readable minimum versions
pip freeze > requirements.lock.txt              # exact versions actually used (cite in the paper)
```

**4. Run the health checks.** *Why:* finding a stopped Docker engine now costs a minute; finding it in hour 3 of a batch costs a day.

```powershell
docker run --rm hello-world
git --version
.\.venv\Scripts\python.exe -c "import anthropic, sentence_transformers, statsmodels, sklearn, pytest, matplotlib, rank_bm25; print('Python stack OK')"
Get-PSDrive C | Select-Object Used,Free
```

**Illustrative output and what to look for:**

```
Hello from Docker!
git version 2.5x.x.windows.1
Python stack OK
       Used          Free
 210.4 GB      96.1 GB
```

- **Healthy:** the whale icon is steady, `Python stack OK` prints, at least 60 GB free.
- **`error during connect ... docker_engine`:** Docker Desktop is not running.
- **`ModuleNotFoundError`:** the `.venv` is not active (no `(.venv)` in the prompt).
- **First sentence-transformers load takes about a minute:** it is downloading the model once. A Hugging Face symlink warning on Windows is harmless.

### 5.4 Safety rules we follow (and why)

| Rule | Reason |
|---|---|
| Run every build in a fresh `--rm` container; never mount the workspace into it | A patch or build cannot damage the host, and runs cannot contaminate each other |
| Remove images we pulled after use; **keep the user's own 186 Docker images** | Disk stays bounded without deleting your data |
| Never open or print `bump/github_packages_credentials.json` | It contains credentials |
| Never send your email or personal details to an external service | Privacy |
| **Never call a paid LLM without your explicit go-ahead and a spending cap** | A retry loop can multiply cost quickly |
| Scan before every push: no secrets, no files over 50 MB | The repository is public on GitHub |

### 5.5 End state of Phase 1

- [x] `docker`, `git`, `python` print versions; Docker Desktop shows "Engine running".
- [x] `.venv/` exists and is **git-ignored**; `requirements.txt` and `requirements.lock.txt` (93 lines) are committed.
- [x] `.gitattributes` with `* -text`; `core.longpaths` enabled.
- [x] Repository pushed to `https://github.com/Tasheen2002/SemFix.git`.
- [ ] **A spending cap is set in the LLM provider's dashboard** (do this before Phase 7).
- [ ] `.env` with `ANTHROPIC_API_KEY` exists and is git-ignored (do this before Phase 7).

### 5.6 Ideal 2026 setup and alternatives

**Ideal:** Windows 11 + WSL 2 (Ubuntu) + Docker Desktop (WSL backend), project folder **inside the WSL filesystem** (bind-mounted builds run several times faster than from `C:\`), 32 GB RAM, wired connection. *Trade-off:* we work from `C:\` because the repository and evidence already live there; WSL would speed Phase 8, so consider moving before the big run.

**Alternative A, GUI installers.** Download Docker Desktop (keep "Use WSL 2" ticked), Python (tick "Add python.exe to PATH"), Git for Windows (defaults), VS Code. Then follow steps 2–4.

**Alternative B, low-RAM laptop or no virtualization.** Use GitHub Codespaces (4 cores, 16 GB; Docker preinstalled) or a university Linux server over VS Code Remote-SSH. Skip WSL.

**Alternative C, fully free LLM.** Install Ollama, run `ollama pull qwen2.5-coder:14b` (use `:7b` on 8 GB machines) and select it with `--model ollama:...`. Expect a lower success rate and report it; that is a legitimate result. **Note:** our `pipeline/llm_claude.py` currently supports only Claude; an Ollama provider would need to be added (small change).

**Alternative D, package managers.** If `winget` is blocked: `scoop install git python` or `choco install git python`.

---

## 6. Check yourself (active recall)

1. Why can neither a signature checker nor a compiler detect a semantic breakage?
2. Why do we run every build inside the case's own Docker image rather than with a local JDK?
3. Why does this repository set `* -text` instead of `autocrlf`?
4. Why is a green test run after a patch only "plausible"?

<details><summary>Answers</summary>

1. The signatures are unchanged and the code compiles; only the behavior differs.
2. Each case needs its own JDK, Maven and offline cache; the image freezes exactly that, so results are reproducible.
3. Conversion would silently change CRLF lines in evidence files and break the SHA-256 checksums.
4. Tests cover only part of the behavior; a patch can pass while being wrong (swallowing an exception, hard-coding a value).
</details>

---

**Next: Part 2** covers reproducing BUMP, the classification protocol (including our two-round AI review and how disputes were settled) and fix mining. Say **Continue** to receive it.
