"""Aggregation and statistics for an experiment run (experiments/runs/<label>/trials.jsonl).

Per condition (handbook part 5):
  BSR majority  per case: REPAIRED in more than n/2 of its trials (the paired binary outcome for the tests)
  BSR any-pass  per case: REPAIRED in at least one trial (reported separately; a "lucky run" view)
  BSR mean      share of all trials REPAIRED
  Verified BSR  as BSR majority, but a REPAIRED trial whose patch fails the researchers' hidden tests
                (coverage/hidden_tests, 9 cases; Case 70 is reported only) does not count (level 2: plausible vs. verified)
  REF           per case: mean over trials of the trial REF; then the mean over cases
  attempts, file requests, tokens, cost, test/build edits
Breakdowns: per mechanism family and per project-dependency group (the 56 cases form 18 groups; 36 are SLF4J).
Paired tests, ONLY on cases that have every compared condition (case-major runs make that the normal case):
  Cochran's Q over all conditions present (BSR majority); McNemar exact for the pairs B-A, C-A, D-B, D-C, D-A
  (b, c, difference, odds ratio b/c); Wilcoxon signed-rank on per-case REF with the matched-pairs rank-biserial r.
  Holm correction across the pairs, separately for BSR and for REF.
Output: experiments/runs/<label>/summary.json and summary.md
Usage:  python -I experiments/aggregate.py <root> --label pilot
"""
import argparse, json, os
from collections import defaultdict

PAIRS = [("B", "A"), ("C", "A"), ("D", "B"), ("D", "C"), ("D", "A")]


def holm(pvals):
    """Holm-adjusted p-values, same order as the input (None stays None)."""
    idx = sorted((p, i) for i, p in enumerate(pvals) if p is not None)
    m, out, running = len(idx), [None] * len(pvals), 0.0
    for rank, (p, i) in enumerate(idx):
        running = max(running, min(1.0, (m - rank) * p))
        out[i] = running
    return out


def mcnemar_exact(b, c):
    from scipy.stats import binomtest
    return 1.0 if b + c == 0 else binomtest(b, b + c, 0.5).pvalue


def cochran_q(table):
    """table: list of rows (one per case) of 0/1 per condition. Returns (Q, df, p)."""
    from scipy.stats import chi2
    k, n = len(table[0]), len(table)
    if n == 0 or k < 2:
        return None, None, None
    col = [sum(r[j] for r in table) for j in range(k)]
    row = [sum(r) for r in table]
    N = sum(row)
    den = k * N - sum(x * x for x in row)
    if den == 0:
        return 0.0, k - 1, 1.0
    q = (k - 1) * (k * sum(x * x for x in col) - N * N) / den
    return q, k - 1, float(chi2.sf(q, k - 1))


def wilcoxon_ref(x, y):
    """Wilcoxon signed-rank (two-sided) and matched-pairs rank-biserial r; (1.0, 0.0) if every difference is 0."""
    from scipy.stats import rankdata, wilcoxon
    d = [a - b for a, b in zip(x, y) if a != b]
    if not d:
        return 1.0, 0.0
    p = float(wilcoxon(x, y, zero_method="wilcox").pvalue)
    ranks = rankdata([abs(v) for v in d])
    pos = sum(r for r, v in zip(ranks, d) if v > 0); neg = sum(r for r, v in zip(ranks, d) if v < 0)
    return p, (pos - neg) / (pos + neg)


# Hidden-test result is reported but does not change Verified BSR. Decided 2026-12-15, before any LLM run: Case 70's
# hidden test uses input that GeoServer is not documented to send, and the developer fix fails it as well.
HIDDEN_REPORTED_ONLY = {70}


def summarize(rows, kb_meta, expected_trials=None, expected_conditions=None):
    # Infrastructure failures and interrupted trials are missing observations.
    unusable = {"INCONCLUSIVE", "LLM_ERROR", "DRY_RUN", "AWAITING_MANUAL_RESPONSE"}
    excluded = [r for r in rows if r["final_verdict"] in unusable]
    rows = [r for r in rows if r["final_verdict"] not in unusable]
    by = defaultdict(list)                                   # (case, cond) -> trial rows
    for r in rows:
        by[(r["case"], r["condition"])].append(r)
    conds = sorted(expected_conditions or {c for _, c in by})
    cases = sorted({k for k, _ in by})
    per_case = {}
    for (case, cond), trs in by.items():
        n = len(trs)
        rep = sum(t["repaired"] for t in trs)
        ver = sum(t["repaired"] if case in HIDDEN_REPORTED_ONLY or "verified" not in t else t["verified"] is True for t in trs)
        per_case[(case, cond)] = dict(n=n, majority=rep > n / 2, any=rep > 0, mean=rep / n,
                                      ref=sum(t["ref"] for t in trs) / n, verified_majority=ver > n / 2)
    out = dict(conditions={}, mechanisms={}, groups={}, paired={}, notes=[])
    if excluded:
        out["notes"].append(f"{len(excluded)} infrastructure or unfinished trial(s) excluded from repair outcomes")
    for cond in conds:
        cs = [c for c in cases if (c, cond) in per_case and
              (expected_trials is None or {t['trial'] for t in by[(c, cond)]} == set(range(1, expected_trials + 1)))]
        if not cs:
            out["notes"].append(f"Condition {cond} has no case with all planned trials")
            continue
        trs = [t for c in cs for t in by[(c, cond)]]
        pc = [per_case[(c, cond)] for c in cs]
        cost = [t.get("trial_cost_usd", t["cost_usd"]) for t in trs if t.get("cost_usd") is not None]
        out["conditions"][cond] = dict(
            cases=len(cs), trials=len(trs),
            bsr_majority=sum(p["majority"] for p in pc) / len(pc), bsr_any=sum(p["any"] for p in pc) / len(pc),
            bsr_mean=sum(t["repaired"] for t in trs) / len(trs), ref_mean=sum(p["ref"] for p in pc) / len(pc),
            verified_bsr_majority=sum(p["verified_majority"] for p in pc) / len(pc),
            hidden_checked=sum(1 for t in trs if (t.get("hidden") or {}).get("verdict") in ("PASS", "FAIL")),
            hidden_not_run=sum(1 for t in trs if (t.get("hidden") or {}).get("verdict") == "NOT_RUN"),
            hidden_failed=sum(1 for t in trs if (t.get("hidden") or {}).get("verdict") == "FAIL"),
            attempts_mean=sum(t["attempts_used"] or 0 for t in trs) / len(trs),
            file_requests=sum(t.get("file_requests", 0) for t in trs),
            tokens=dict(input=sum(t["tokens"]["input"] for t in trs), output=sum(t["tokens"]["output"] for t in trs),
                        thinking=sum(t["tokens"]["thinking"] for t in trs)),
            cost_usd=round(sum(cost), 4) if cost else None,
            repaired_with_test_edit=sum(1 for t in trs if t["repaired"] and t.get("any_test_edit")),
            repaired_with_build_edit=sum(1 for t in trs if t["repaired"] and t.get("any_build_edit")),
            verdicts={v: sum(1 for t in trs if t["final_verdict"] == v) for v in sorted({t["final_verdict"] for t in trs})})
        for key, name in (("mechanisms", "mechanism"), ("groups", "group")):
            agg = defaultdict(lambda: [0, 0])
            for c in cs:
                g = kb_meta.get(c, {}).get(name, "unknown")
                agg[g][0] += per_case[(c, cond)]["majority"]; agg[g][1] += 1
            for g, (rep, n) in agg.items():
                out[key].setdefault(g, {})[cond] = f"{rep}/{n}"
    # paired analysis on complete cases only
    complete = [c for c in cases if all((c, k) in per_case and
                (expected_trials is None or {t['trial'] for t in by[(c, k)]} == set(range(1, expected_trials + 1)))
                for k in conds)]
    dropped = len(cases) - len(complete)
    if dropped:
        out["notes"].append(f"{dropped} case(s) lack some condition or planned trial and are left out of the paired tests")
    if len(conds) >= 2 and complete:
        q, df, p = cochran_q([[int(per_case[(c, k)]["majority"]) for k in conds] for c in complete])
        out["paired"]["cochran_q"] = dict(conditions=conds, cases=len(complete), Q=q, df=df, p=p)
    pairs = [(x, y) for x, y in PAIRS if x in conds and y in conds] if complete else []
    res = []
    for x, y in pairs:
        bx = [per_case[(c, x)]["majority"] for c in complete]; by_ = [per_case[(c, y)]["majority"] for c in complete]
        b = sum(1 for u, v in zip(bx, by_) if u and not v); c_ = sum(1 for u, v in zip(bx, by_) if v and not u)
        rx = [per_case[(c, x)]["ref"] for c in complete]; ry = [per_case[(c, y)]["ref"] for c in complete]
        pw, rb = wilcoxon_ref(rx, ry)
        res.append(dict(pair=f"{x} vs {y}", cases=len(complete), b=b, c=c_, bsr_diff=(b - c_) / len(complete),
                        odds_ratio=None if c_ == 0 else b / c_, p_mcnemar=mcnemar_exact(b, c_),
                        ref_diff=sum(rx) / len(rx) - sum(ry) / len(ry), p_wilcoxon=pw, rank_biserial=rb))
    for name, key in (("p_mcnemar", "p_mcnemar_holm"), ("p_wilcoxon", "p_wilcoxon_holm")):
        adj = holm([r[name] for r in res])
        for r, v in zip(res, adj):
            r[key] = v
    out["paired"]["pairs"] = res
    if len(complete) < 20:
        out["notes"].append(f"only {len(complete)} complete cases: the tests have little power; treat p-values as descriptive")
    return out


def kb_metadata(root):
    meta = {}
    for l in open(os.path.join(root, "kb", "entries.jsonl"), encoding="utf-8"):
        if l.strip():
            e = json.loads(l)
            meta[e["case_number"]] = dict(mechanism=e["behavior"]["mechanism_family"], group=e["leakage"]["project_dependency_group"])
    return meta


def to_markdown(label, s):
    L = [f"# Experiment summary: {label}", "", "| Condition | Cases | Trials | BSR majority | Verified BSR | BSR any | BSR mean | REF | Hidden failed/checked | Attempts | Tokens in/out/think | Cost |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in s["conditions"].items():
        t = v["tokens"]
        L.append(f"| {k} | {v['cases']} | {v['trials']} | {v['bsr_majority']:.1%} | {v['verified_bsr_majority']:.1%} | {v['bsr_any']:.1%} | {v['bsr_mean']:.1%} | {v['ref_mean']:.2f} | {v['hidden_failed']}/{v['hidden_checked']} | "
                 f"{v['attempts_mean']:.2f} | {t['input']}/{t['output']}/{t['thinking']} | {'' if v['cost_usd'] is None else '$%.2f' % v['cost_usd']} |")
    q = s["paired"].get("cochran_q")
    if q:
        L += ["", f"Cochran's Q over {', '.join(q['conditions'])} ({q['cases']} cases): Q = {q['Q']:.3f}, df = {q['df']}, p = {q['p']:.4f}"]
    if s["paired"].get("pairs"):
        L += ["", "| Pair | b | c | BSR diff | p McNemar (Holm) | REF diff | p Wilcoxon (Holm) | r |", "|---|---|---|---|---|---|---|---|"]
        for r in s["paired"]["pairs"]:
            L.append(f"| {r['pair']} | {r['b']} | {r['c']} | {r['bsr_diff']:+.1%} | {r['p_mcnemar']:.4f} ({r['p_mcnemar_holm']:.4f}) | "
                     f"{r['ref_diff']:+.2f} | {r['p_wilcoxon']:.4f} ({r['p_wilcoxon_holm']:.4f}) | {r['rank_biserial']:+.2f} |")
    L += ["", "## By mechanism (BSR majority)", "", "| Mechanism | " + " | ".join(s["conditions"]) + " |", "|---|" + "---|" * len(s["conditions"])]
    for g, v in sorted(s["mechanisms"].items()):
        L.append(f"| {g} | " + " | ".join(v.get(k, "") for k in s["conditions"]) + " |")
    if s["notes"]:
        L += ["", "**Notes:** " + "; ".join(s["notes"])]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("root"); ap.add_argument("--label", required=True)
    a = ap.parse_args(argv)
    d = os.path.join(a.root, "experiments", "runs", a.label)
    rows = {}
    recorded_cost = 0.0
    for l in open(os.path.join(d, "trials.jsonl"), encoding="utf-8"):
        if l.strip():
            r = json.loads(l); rows[(r["case"], r["condition"], r["trial"])] = r
            recorded_cost += r.get("cost_usd") or 0.0
    final = [r for r in rows.values() if r["final_verdict"] not in ("LLM_ERROR", "DRY_RUN", "AWAITING_MANUAL_RESPONSE")]
    if not final:
        print(f"no finished trials in {d} (dry-run, waiting or LLM-error rows are not results)"); return
    config_path = os.path.join(d, "run_config.json")
    config = json.load(open(config_path, encoding="utf-8")) if os.path.exists(config_path) else {}
    s = summarize(list(rows.values()), kb_metadata(a.root), config.get("trials"), config.get("conditions"))
    if config.get("cases") and config.get("conditions") and config.get("trials"):
        planned = {(case, condition, trial) for case in config["cases"] for condition in config["conditions"]
                   for trial in range(1, config["trials"] + 1)}
        completed = {key for key, row in rows.items() if row["final_verdict"] in ("REPAIRED", "NOT_REPAIRED")}
        s["planned_trials"] = len(planned)
        s["completed_trials"] = len(completed & planned)
        s["missing_trials"] = len(planned - completed)
        s["notes"].insert(0, f"Completed {s['completed_trials']} of {s['planned_trials']} planned trials; {s['missing_trials']} outstanding")
    s["total_recorded_cost_usd"] = round(recorded_cost, 6)
    s["notes"].append(f"Total estimated API cost at configured rates, including interrupted and superseded trials: ${recorded_cost:.4f}")
    s["kb_sha256"] = sorted({r.get("kb_sha256") for r in final})
    s["models_served"] = sorted({m for r in final for m in r.get("model_served", [])})
    if len(s["kb_sha256"]) > 1:
        s["notes"].append("MORE THAN ONE KB FINGERPRINT in this run")
    json.dump(s, open(os.path.join(d, "summary.json"), "w", encoding="utf-8"), indent=1)
    open(os.path.join(d, "summary.md"), "w", encoding="utf-8").write(to_markdown(a.label, s))
    print(to_markdown(a.label, s))


if __name__ == "__main__":
    main()
