"""Experiment runner for the 2x2 design (A, B, C, D) x n trials over the 56 BEHAVIORAL cases.

Each (case, condition, trial) is one call of pipeline/scripts/repair.py with --preset <condition> and its own label
`<label>__<condition>__t<trial>`, so the pipeline's own records stay the single source of detail. This script adds:
  * CASE-MAJOR order: for each case, every trial of every condition is finished before the next case starts. If the
    run stops (budget, quota, crash), every finished case has all its conditions, so the paired tests stay valid.
  * one TRIAL ROW per (case, condition, trial) in experiments/runs/<label>/trials.jsonl, with: model requested and
    served, KB fingerprint, scorer and gate, retrieved cases, attempts, file requests, every attempt's verdict,
    REF per attempt, tokens (input, output, thinking, cached) and cost, flaky, test/build edits, time.
  * RESUME: a finished trial row is never repeated (no paid call is ever made twice). LLM_ERROR stops the run; the
    trial is redone on resume. INCONCLUSIVE (infrastructure) is redone ONCE on resume; the first record is kept as
    case<N>.inconclusive1.json.
  * BUDGET: --max-cost (USD) stops the run after the current case; prices come only from --price-in/--price-out
    (USD per 1M tokens; thinking tokens are billed as output). No prices are built in.

HIDDEN TESTS (level 2): for a REPAIRED trial in a case with researcher hidden tests (coverage/hidden_tests: 13, 20, 70,
181), the REPAIRED patch is also run against them (Docker, free; never shown to the LLM). row["verified"] is False if
they fail. Differential tests (181) must reproduce the PRE output exactly. --no-hidden skips this.

REF (handbook part 5): best fraction of the originally failing test classes fixed by an attempt with no regression;
1.0 if REPAIRED; 0 for attempts without a harness result. Cases without recorded failing-class names: 1.0 if REPAIRED
else 0. Class level: it differs from Byam's metric of the same name.

Usage:
  python -I experiments/run_experiment.py <root> --label pilot --conditions A,D --cases 13,1,70,20,163 --trials 1 \
      --provider gemini --model <id> [--thinking low] [--price-in X --price-out Y --max-cost 5]
  python -I experiments/run_experiment.py <root> --label dry --conditions A,B,C,D --cases 13 --provider manual --dry-run
"""
import argparse, datetime, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONDITIONS = ("A", "B", "C", "D")
NOT_DONE = (None, "LLM_ERROR", "AWAITING_MANUAL_RESPONSE", "DRY_RUN")   # redone on resume; never counted in results


def trial_label(label, cond, trial):
    return f"{label}__{cond}__t{trial}"


def ref_of_attempt(h):
    """REF of one attempt from its harness result (None if the attempt was not judged)."""
    if h is None:
        return None
    if h.get("verdict") == "REPAIRED":
        return 1.0
    targets = h.get("target_classes") or {}
    if not targets or h.get("regression_count", 0) or h.get("regressions"):
        return 0.0
    return sum(1 for v in targets.values() if v == "passed") / len(targets)


def trial_row(root, label, cond, trial, case, price_in=None, price_out=None, seconds=None):
    """Build the trial row from the pipeline record and the harness results it points to."""
    P = lambda *x: os.path.join(root, *x)
    rec = json.load(open(P("pipeline", "runs", trial_label(label, cond, trial), f"case{case}.json"), encoding="utf-8"))
    attempts, tok = [], dict(input=0, output=0, thinking=0, cached=0)
    claude = rec.get("provider") == "claude"
    if claude:
        tok["cache_creation"] = 0
    served = set()
    for at in rec["attempts"]:
        h = None
        if at.get("harness_result") and os.path.exists(P(at["harness_result"])):
            h = json.load(open(P(at["harness_result"]), encoding="utf-8"))
        u = (at.get("llm") or {}).get("usage") or {}
        tok["input"] += u.get("input_tokens", 0) or 0
        tok["output"] += u.get("output_tokens", 0) or 0
        tok["thinking"] += u.get("thinking_tokens", 0) or 0
        tok["cached"] += (u.get("cached_input_tokens") or u.get("cache_read_input_tokens") or 0)
        if claude:
            read = u.get("cache_read_input_tokens") or 0
            created = u.get("cache_creation_input_tokens") or 0
            tok["input"] += read + created  # Anthropic reports these outside input_tokens.
            tok["cache_creation"] += created
        if (at.get("llm") or {}).get("model_served"):
            served.add(at["llm"]["model_served"])
        attempts.append(dict(attempt=at["attempt"], verdict=at.get("verdict") or at.get("status"),
                             failed_checks=at.get("failed_checks"), ref=ref_of_attempt(h), flaky=at.get("flaky", False),
                             edits_tests=at.get("edits_tests"), edits_build=at.get("edits_build"),
                             requested=at.get("requested"), tokens=dict(input=u.get("input_tokens", 0), output=u.get("output_tokens", 0),
                                                                        thinking=u.get("thinking_tokens", 0))))
    refs = [x["ref"] for x in attempts if x["ref"] is not None]
    final = rec.get("final_verdict")
    cost = None
    if price_in is not None and price_out is not None:
        priced_input = tok["input"]
        if claude:
            priced_input += 0.25 * tok["cache_creation"] - 0.9 * tok["cached"]  # five-minute write/read rates
        cost = round((priced_input * price_in + (tok["output"] + tok["thinking"]) * price_out) / 1e6, 6)
    return dict(label=label, case=case, condition=cond, trial=trial, preset=rec.get("preset"), final_verdict=final,
                repaired=final == "REPAIRED", ref=1.0 if final == "REPAIRED" else (max(refs) if refs else 0.0),
                attempts_used=rec.get("attempts_used"), max_attempts=rec.get("max_attempts"),
                file_requests=rec.get("file_requests_used", 0), attempts=attempts,
                model_requested=rec.get("model"), model_served=sorted(served), provider=rec.get("provider"),
                thinking=rec.get("thinking"), effort=rec.get("effort"), kb_sha256=rec.get("kb_sha256"), scorer=rec.get("scorer"), gate=rec.get("gate"),
                level=rec.get("level"), retrieval_k=rec.get("k"), include_researcher_written=rec.get("include_researcher_written"),
                strict_guards=rec.get("strict_guards"), retrieved=[r["case"] for r in rec.get("retrieved", [])], tokens=tok, cost_usd=cost,
                any_test_edit=any(x.get("edits_tests") for x in attempts), any_build_edit=any(x.get("edits_build") for x in attempts),
                seconds=seconds, date=rec.get("date"), record=f"pipeline/runs/{trial_label(label, cond, trial)}/case{case}.json")


def hidden_verdict(res, pre_obs=None):
    """Level-2 verdict from a hidden-test run on an LLM patch: PASS / FAIL / NOT_RUN.
    Differential tests (they print HIDDEN_OUT lines) pass only if every output equals the PRE output."""
    r = res.get("LLM") or {}
    if r.get("result") != "PASS":
        return "FAIL" if r.get("result") in ("FAIL", "FIX_APPLY_FAILED") else "NOT_RUN"
    if pre_obs:
        return "PASS" if r.get("observations") == pre_obs else "FAIL"
    return "PASS"


def run_hidden(root, label, cond, trial, case, rec):
    """Run the researchers' hidden tests (coverage/hidden_tests/case<N>) on the REPAIRED patch of this trial.
    Returns None if the case has no hidden tests or the trial is not REPAIRED. Never shown to the LLM."""
    P = lambda *x: os.path.join(root, *x)
    if rec.get("final_verdict") != "REPAIRED" or not os.path.isdir(P("coverage", "hidden_tests", f"case{case}")):
        return None
    patch = next((a["patch"] for a in reversed(rec["attempts"]) if a.get("verdict") == "REPAIRED" and a.get("patch")), None)
    if not patch:
        return dict(verdict="NOT_RUN", detail=None)
    out = P("experiments", "runs", label, "hidden", f"case{case}_{cond}_t{trial}.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    subprocess.run([sys.executable, "-I", P("coverage", "scripts", "run_hidden_tests.py"), root, "--cases", str(case),
                    "--patch", P(patch), "--variant", "LLM", "--out", out])
    if not os.path.exists(out):
        return dict(verdict="NOT_RUN", detail=None)
    res = json.load(open(out, encoding="utf-8"))
    ref = json.load(open(P("coverage", "hidden_tests", "results.json"), encoding="utf-8")).get(str(case), {})
    pre_obs = (ref.get("PRE") or {}).get("observations")
    return dict(verdict=hidden_verdict(res, pre_obs), per_class=(res.get("LLM") or {}).get("per_class"),
                detail=os.path.relpath(out, root).replace(os.sep, "/"))


def load_rows(path):
    rows = {}
    if os.path.exists(path):
        for l in open(path, encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                rows[(r["case"], r["condition"], r["trial"])] = r      # later rows replace earlier ones (re-runs)
    return rows


def total_recorded_cost(path):
    """Include all billed trial rows, even when a retry supersedes the result."""
    if not os.path.exists(path):
        return 0.0
    with open(path, encoding="utf-8") as f:
        return sum(json.loads(line).get("cost_usd") or 0.0 for line in f if line.strip())


def select_batch(cases, batch, size=8):
    if batch is None:
        return cases
    start = (batch - 1) * size
    if batch < 1 or start >= len(cases):
        raise ValueError(f"batch must be between 1 and {(len(cases) + size - 1) // size}")
    return cases[start:start + size]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("root"); ap.add_argument("--label", required=True); ap.add_argument("--cases", required=True)
    ap.add_argument("--conditions", default="A,B,C,D"); ap.add_argument("--trials", type=int, default=1)
    ap.add_argument("--batch", type=int, help="run an eight-case batch from the full case list (starting at 1)")
    ap.add_argument("--provider", required=True); ap.add_argument("--model"); ap.add_argument("--thinking")
    ap.add_argument("--effort", default="high", help="Claude reasoning effort (fixed within a run)")
    ap.add_argument("--price-in", type=float); ap.add_argument("--price-out", type=float); ap.add_argument("--max-cost", type=float)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-hidden", action="store_true", help="do not run the hidden tests on REPAIRED patches")
    a = ap.parse_args(argv)
    root = a.root
    P = lambda *x: os.path.join(root, *x)
    conds = [c.strip() for c in a.conditions.split(",")]
    assert all(c in CONDITIONS for c in conds), conds
    if a.max_cost is not None and (a.price_in is None or a.price_out is None):
        sys.exit("--max-cost needs --price-in and --price-out")
    if a.cases == "all":
        cases = sorted(c["case"] for c in json.load(open(P("fix_mining", "cases.json"), encoding="utf-8")))
    else:
        cases = [int(x) for x in a.cases.split(",")]
    try:
        selected_cases = select_batch(cases, a.batch)
    except ValueError as exc:
        ap.error(str(exc))
    out_dir = P("experiments", "runs", a.label); os.makedirs(out_dir, exist_ok=True)
    trials_path = os.path.join(out_dir, "trials.jsonl")
    config_path = os.path.join(out_dir, "run_config.json")
    config = dict(label=a.label, started=datetime.datetime.now().isoformat(timespec="seconds"), cases=cases,
                  conditions=conds, trials=a.trials, provider=a.provider, model=a.model, thinking=a.thinking, effort=a.effort,
                  price_in=a.price_in, price_out=a.price_out, max_cost=a.max_cost, dry_run=a.dry_run,
                  no_hidden=a.no_hidden)
    if os.path.exists(config_path):
        previous_config = json.load(open(config_path, encoding="utf-8"))
        fixed_keys = ("cases", "conditions", "trials", "provider", "model", "thinking", "effort", "price_in", "price_out", "no_hidden")
        defaults = {"no_hidden": False, "effort": "high"}
        changed = [key for key in fixed_keys if previous_config.get(key, defaults.get(key)) != config[key]]
        if changed:
            sys.exit(f"Run {a.label} already has a different configuration ({', '.join(changed)}); use a new label.")
        if a.dry_run and not previous_config.get("dry_run"):
            sys.exit(f"Run {a.label} already contains live experiment settings; use a new dry-run label.")
        config["started"] = previous_config["started"]
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=1)
    rows = load_rows(trials_path)
    spent = total_recorded_cost(trials_path)
    if a.batch is not None:
        print(f"Batch {a.batch}: cases {','.join(map(str, selected_cases))}", flush=True)
    for case in selected_cases:                          # case-major; config retains the full planned set
        if a.max_cost is not None and spent >= a.max_cost:
            print(f"budget reached (${spent:.2f} >= ${a.max_cost:.2f}); stopping before case {case}")
            break
        for trial in range(1, a.trials + 1):
            for cond in conds:
                key = (case, cond, trial)
                prev = rows.get(key)
                if prev and prev["final_verdict"] not in NOT_DONE and not a.dry_run:
                    if prev["final_verdict"] != "INCONCLUSIVE" or prev.get("inconclusive_retried"):
                        continue
                tl = trial_label(a.label, cond, trial)
                rec_path = P("pipeline", "runs", tl, f"case{case}.json")
                retried = False
                if prev and prev["final_verdict"] == "INCONCLUSIVE" and os.path.exists(rec_path):
                    shutil.move(rec_path, rec_path.replace(".json", ".inconclusive1.json")); retried = True
                cmd = [sys.executable, "-I", P("pipeline", "scripts", "repair.py"), root, "--cases", str(case), "--preset", cond,
                       "--label", tl, "--provider", a.provider]
                if a.model: cmd += ["--model", a.model]
                if a.thinking: cmd += ["--thinking", a.thinking]
                if a.provider == "claude": cmd += ["--effort", a.effort]
                if a.dry_run: cmd += ["--dry-run"]
                t0 = datetime.datetime.now()
                subprocess.run(cmd)
                secs = round((datetime.datetime.now() - t0).total_seconds())
                if not os.path.exists(rec_path):
                    sys.exit(f"case {case} {cond} t{trial}: no pipeline record was written; stopping")
                row = trial_row(root, a.label, cond, trial, case, a.price_in, a.price_out, secs)
                row["inconclusive_retried"] = retried
                h = None if (a.no_hidden or a.dry_run) else run_hidden(root, a.label, cond, trial, case,
                                                                       json.load(open(rec_path, encoding="utf-8")))
                if a.no_hidden and row["repaired"] and os.path.isdir(P("coverage", "hidden_tests", f"case{case}")):
                    h = dict(verdict="NOT_RUN", detail=None)
                row["hidden"] = h
                row["verified"] = None if h and h["verdict"] == "NOT_RUN" else row["repaired"] and (h is None or h["verdict"] == "PASS")
                with open(trials_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(row) + "\n")
                rows[key] = row
                spent += row.get("cost_usd") or 0
                print(f"[{cond}] case {case} trial {trial} -> {row['final_verdict']}"
                      + (f" hidden={h['verdict']}" if h else "") + f" attempts={row['attempts_used']} "
                      f"REF={row['ref']:.2f} tokens={sum(row['tokens'][kind] for kind in ('input', 'output', 'thinking'))}" + (f" cost=${row['cost_usd']:.4f}" if row['cost_usd'] is not None else ""), flush=True)
                if row["final_verdict"] == "LLM_ERROR":
                    sys.exit("LLM error: run stopped. Re-run the same command later; finished trials are kept.")
                if row["final_verdict"] == "AWAITING_MANUAL_RESPONSE":
                    sys.exit("waiting for a manual response (see the pipeline record); paste it, then re-run the same command.")
        if a.max_cost is not None and spent >= a.max_cost:
            print(f"budget reached (${spent:.2f} >= ${a.max_cost:.2f}) after case {case}; stopping with every finished case complete")
            break
    print(f"done. trials: {trials_path}  spent: ${spent:.4f}")


if __name__ == "__main__":
    main()
