"""Automated repair pipeline: breakage -> retrieval (RAG) -> prompt -> LLM -> patch -> harness -> feedback -> retry.

Per case:
  1. read the BREAKING log (symptoms only) and the update (dependency, old/new version)
  2. collect code context from the project at the breaking commit
  3. retrieve similar past cases from the KB (condition `rag`), leakage-safe at --level (default L2); none for `no_rag`
  4. up to --attempts times: build prompt (+ feedback from the previous attempt), ask the LLM, extract the diff,
     evaluate it with harness/scripts/evaluate_patch.py; stop at REPAIRED
  5. record everything in pipeline/runs/<label>/case<N>.json (retrieved ids, prompt sizes, model, patches, verdicts)

Providers: manual (no key: prompts to files, answers read from files), claude (Anthropic SDK), oracle (pipeline test
only: returns the frozen fix). --dry-run builds and saves the prompts only (no LLM, no Docker).
Usage:
  python -I repair.py <root> --cases 13,28 --condition rag --provider manual --label trial1 [--dry-run]
  python -I repair.py <root> --cases all --condition no_rag --provider claude --model claude-opus-5-5 --label expA
"""
import argparse, csv, datetime, json, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))     # pipeline/scripts: context, prompt, tools, providers
ap = argparse.ArgumentParser()
ap.add_argument("root"); ap.add_argument("--cases", required=True); ap.add_argument("--label", required=True)
ap.add_argument("--condition", choices=["rag", "no_rag"], default="rag"); ap.add_argument("--level", default="L2", choices=["L1", "L2", "L3"])
ap.add_argument("--k", type=int, default=3); ap.add_argument("--no-researcher-written", action="store_true")
ap.add_argument("--scorer", choices=["rrf", "hybrid", "bm25"], default="rrf",
                help="rrf = dense+hybrid fusion with the relevance gate (experiment default); hybrid/bm25 = lexical, no gate")
ap.add_argument("--provider", choices=["manual", "claude", "gemini", "oracle", "oracle_retry", "oracle_read"], default="manual")
ap.add_argument("--model"); ap.add_argument("--effort", default="high")
ap.add_argument("--thinking", help="gemini only: minimal|low|medium|high|xhigh or a token budget; keep one value per study")
ap.add_argument("--attempts", type=int, default=3)
ap.add_argument("--context-budget", type=int, default=60000); ap.add_argument("--dry-run", action="store_true")
ap.add_argument("--preset", choices=["A", "B", "C", "D"],
                help="handbook 2x2 design: A single/no RAG, B single+RAG, C agentic/no RAG, D agentic+RAG (sets --condition, --attempts, --agentic)")
ap.add_argument("--agentic", action="store_true", help="enable the READ_FILE tool (a request uses one attempt)")
ap.add_argument("--strict-guards", action="store_true",
                help="variant: block patches that edit pom.xml/build files or src/test (handbook guards). Default: allow, judge with the 5 checks")
a = ap.parse_args()
if a.preset:
    from tools import PRESETS
    a.condition, a.attempts, a.agentic = (PRESETS[a.preset][k] for k in ("condition", "attempts", "agentic"))
ROOT = a.root
P = lambda *x: os.path.join(ROOT, *x)
from context import Repo, breakage_from_log, code_context, read_log
import tools
from prompt import build_prompt
sys.path.insert(0, P("kb", "scripts"))
import retrieve

cases = {c["case"]: c for c in json.load(open(P("fix_mining", "cases.json"), encoding="utf-8"))}
cls = {r["case_id"]: r for r in csv.DictReader(open(P("results", "classification_v1.0", "behavioral_classification.csv"), encoding="utf-8"))}
index = {int(r["case_number"]): r for r in csv.DictReader(open(P("fix_mining", "fixes_v1.0", "fix_index.csv"), encoding="utf-8"))}
KB = retrieve.load(ROOT); KB_SHA = retrieve.kb_fingerprint(ROOT)
GATE = retrieve.DEFAULT_GATE if a.scorer == "rrf" else None
IX = retrieve.Index(KB, dense_model="sentence-transformers/all-MiniLM-L6-v2" if a.scorer == "rrf" and a.condition == "rag" else None, root=ROOT)
KBN = {e["case_number"]: e for e in KB}
todo = sorted(cases) if a.cases == "all" else [int(x) for x in a.cases.split(",")]
run_dir = P("pipeline", "runs", a.label); os.makedirs(os.path.join(run_dir, "patches"), exist_ok=True)

DIFF = re.compile(r"```diff\s*\n(.*?)```", re.S)


def extract_patch(text):
    if not text:
        return None
    blocks = DIFF.findall(text)
    if not blocks:
        return None
    p = blocks[-1]
    p = re.sub(r"^(?!diff --git)(---|\+\+\+) (?!a/|b/|/dev/null)(\S+)", lambda m: f"{m.group(1)} {'a' if m.group(1) == '---' else 'b'}/{m.group(2)}", p, flags=re.M)
    return p if p.endswith("\n") else p + "\n"


def error_excerpt(log_path, limit=60):
    lines = read_log(log_path)
    keep = []
    for i, l in enumerate(lines):
        if re.search(r"<<< (FAILURE|ERROR)!|COMPILATION ERROR|\[ERROR\] /|error: (patch failed|corrupt patch|while searching)|APPLY_FAILED", l):
            keep += lines[i:i + 6]
        if len(keep) > limit:
            break
    return "\n".join(keep[:limit])


def provider_for(n):
    if a.provider == "manual":
        from llm_manual import ManualProvider
        return ManualProvider(run_dir)
    if a.provider in ("oracle", "oracle_retry", "oracle_read"):
        from llm_manual import OracleProvider, OracleRetryProvider, OracleReadProvider
        cls_ = dict(oracle=OracleProvider, oracle_retry=OracleRetryProvider, oracle_read=OracleReadProvider)[a.provider]
        return cls_(open(P("fix_mining", "fixes_v1.0", index[n]["patch"]), encoding="utf-8").read())
    if a.provider == "gemini":
        from llm_gemini import GeminiProvider, load_env
        load_env(ROOT)                                   # key from the git-ignored .env; never printed or recorded
        return GeminiProvider(model=a.model, thinking=a.thinking)
    from llm_claude import ClaudeProvider, DEFAULT_MODEL
    from llm_gemini import load_env
    load_env(ROOT)                                       # Claude also reads credentials from the git-ignored .env
    return ClaudeProvider(model=a.model or DEFAULT_MODEL, effort=a.effort, fallbacks=False)


for n in todo:
    c = cases[n]; kbe = KBN[n]
    out_json = os.path.join(run_dir, f"case{n}.json")
    if os.path.exists(out_json) and not a.dry_run:
        prev = json.load(open(out_json, encoding="utf-8"))
        if prev.get("final_verdict") not in (None, "AWAITING_MANUAL_RESPONSE", "LLM_ERROR"):   # LLM_ERROR: retried on resume
            print(f"case {n}: done ({prev['final_verdict']}), skipping"); continue
    log_path = P(cls[c["id"]]["breaking_log"])
    prefixes = tuple(sorted({".".join(t.split(".")[:3]) + "." for t in kbe["breakage"]["failing_test_classes"] if t.count(".") >= 3}))
    breakage = breakage_from_log(log_path, f"{c['group']}:{c['artifact']}", c["old"], c["new"], prefixes)
    repo = Repo(P("fix_mining", "repos", c["repo"]), c["id"])
    ctx = code_context(repo, breakage, a.context_budget)       # repo stays open: READ_FILE (conditions C, D) reads from it
    examples, retrieved = [], []
    if a.condition == "rag":
        q = dict(case_number=n, breakage=dict(kbe["breakage"], **{k: breakage[k] for k in ("failing_test_classes", "exception_types", "error_lines", "slf4j_console")}),
                 leakage=kbe["leakage"])
        retrieved = IX.retrieve(q, a.level, a.k, a.scorer, not a.no_researcher_written, True, GATE)
        examples = [KBN[r["case_number"]] for r in retrieved]
    rec = dict(case=n, label=a.label, condition=a.condition, level=a.level, k=a.k, include_researcher_written=not a.no_researcher_written,
               scorer=a.scorer, gate=GATE, kb_sha256=KB_SHA, preset=a.preset, agentic=a.agentic, max_attempts=a.attempts,
               strict_guards=a.strict_guards,
               provider=a.provider, model=a.model, effort=a.effort, thinking=a.thinking, date=datetime.date.today().isoformat(),
               retrieved=[dict(case=r["case_number"], mechanism=r["mechanism"], fix_author=r["fix_author"], score=r["score"]) for r in retrieved],
               context_files=[dict(path=p, kind=k, chars=len(t)) for p, k, t in ctx], breakage=breakage, attempts=[])
    prov = provider_for(n); feedback = None; final = None
    extra_files, tool_note, tool_chars = [], None, 0
    for k in range(1, a.attempts + 1):
        system, user = build_prompt(breakage, ctx, examples, feedback, agentic=a.agentic, extra_files=extra_files,
                                    attempts_left=a.attempts - k + 1, tool_note=tool_note)
        tag = f"case{n}_attempt{k}"
        if a.dry_run:
            os.makedirs(os.path.join(run_dir, "prompts"), exist_ok=True)
            open(os.path.join(run_dir, "prompts", tag + ".md"), "w", encoding="utf-8").write(f"<!-- SYSTEM -->\n{system}\n\n<!-- USER -->\n{user}\n")
            rec["attempts"].append(dict(attempt=k, prompt_chars=len(system) + len(user))); final = "DRY_RUN"; break
        prov.tag = tag
        os.makedirs(os.path.join(run_dir, "prompts"), exist_ok=True)
        open(os.path.join(run_dir, "prompts", tag + ".md"), "w", encoding="utf-8").write(f"<!-- SYSTEM -->\n{system}\n\n<!-- USER -->\n{user}\n")
        try:
            resp = prov.complete(system, user)
        except Exception as exc:     # quota used up, network, server error after retries: save and stop the run cleanly
            rec["attempts"].append(dict(attempt=k, prompt_chars=len(system) + len(user), status="LLM_ERROR",
                                        error=f"{type(exc).__name__}: {str(exc)[:500]}"))
            final = "LLM_ERROR"; break
        att = dict(attempt=k, prompt_chars=len(system) + len(user), llm={x: v for x, v in resp.items() if x != "text"})
        if resp.get("stop_reason") == "awaiting_manual_response":
            att["status"] = f"waiting for {resp['awaiting']}"; rec["attempts"].append(att); final = "AWAITING_MANUAL_RESPONSE"; break
        open(os.path.join(run_dir, f"{tag}_response.md"), "w", encoding="utf-8").write(resp["text"] or "")
        patch = extract_patch(resp["text"])
        if patch is None and a.agentic:
            wanted = tools.parse_file_requests(resp["text"])
            if wanted:          # a file request uses this attempt; nothing is changed, so the checker is not run
                served, refused, tool_chars = tools.read_files(repo, wanted, tool_chars)
                extra_files += [f for f in served if f[0] not in {p for p, _ in extra_files}]
                tool_note = tools.tool_feedback(served, refused)
                att.update(verdict="FILE_REQUEST", requested=wanted, served=[p for p, _ in served],
                           refused=[dict(path=p, why=w) for p, w in refused])
                rec["attempts"].append(att)
                continue
        if patch is None:
            att["verdict"] = "NO_PATCH_IN_RESPONSE"; rec["attempts"].append(att)
            feedback = dict(failed_checks=["APPLIES"], build=dict(status="NONE", tests=0, failures=0, errors=0),
                            apply_error="your answer contained no ```diff block")
            continue
        att.update(tools.edit_flags(patch))          # does this patch edit tests or build files? (the audit looks at each)
        blocked = tools.check_guards(patch) if a.strict_guards else None
        if blocked:                                  # strict variant: rejected before the checker runs; costs the attempt
            att.update(verdict="GUARD_BLOCKED", guard=blocked["error_type"]); rec["attempts"].append(att)
            feedback = dict(failed_checks=["GUARD"], build=dict(status="NONE", tests=0, failures=0, errors=0),
                            apply_error=blocked["output"])
            continue
        pf = os.path.join(run_dir, "patches", f"{tag}.patch")
        open(pf, "w", encoding="utf-8", newline="\n").write(patch)
        hl = f"{a.label}__attempt{k}"
        subprocess.run([sys.executable, "-I", P("harness", "scripts", "evaluate_patch.py"), ROOT, "--case", str(n), "--patch", pf, "--label", hl])
        hres = json.load(open(P("harness", "runs", hl, f"case{n}.json"), encoding="utf-8"))
        att.update(verdict=hres["verdict"], failed_checks=hres["failed_checks"], patch=os.path.relpath(pf, ROOT),
                   harness_result=f"harness/runs/{hl}/case{n}.json", flaky=hres.get("flaky", False))
        rec["attempts"].append(att)
        if hres["verdict"] == "REPAIRED":
            final = "REPAIRED"; break
        if hres["verdict"] == "INCONCLUSIVE":
            final = "INCONCLUSIVE"; break          # infrastructure problem: do not spend LLM attempts on it
        feedback = dict(hres, error_excerpt=error_excerpt(P(hres["log"])),
                        apply_error=None if hres["checks"]["APPLIES"] is True else error_excerpt(P(hres["log"])))
    repo.close()
    rec["final_verdict"] = final or "NOT_REPAIRED"
    rec["attempts_used"] = len(rec["attempts"])
    rec["file_requests_used"] = sum(1 for x in rec["attempts"] if x.get("verdict") == "FILE_REQUEST")
    json.dump(rec, open(out_json, "w", encoding="utf-8"), indent=1)
    if final == "LLM_ERROR":
        print(f"case {n}: LLM error, run stopped (resume later with the same command): {rec['attempts'][-1]['error']}", flush=True)
        break
    print(f"case {n} [{a.label}/{a.condition}/{a.provider}] {rec['final_verdict']}  attempts={rec['attempts_used']}  "
          f"retrieved={[r['case'] for r in rec['retrieved']]}  context={len(ctx)} files / {sum(len(t) for _, _, t in ctx)} chars", flush=True)
