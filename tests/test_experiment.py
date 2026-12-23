"""Unit tests for the experiment runner and the aggregation (fake records; no Docker, no LLM, no network).

Run:  .venv/Scripts/python -m pytest tests/test_experiment.py -q
"""
import json, os, sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import aggregate as ag  # noqa: E402
import run_experiment as rx  # noqa: E402


# ---------- REF ----------
def test_ref_repaired_is_one():
    assert rx.ref_of_attempt(dict(verdict="REPAIRED", target_classes={"a": "failed"})) == 1.0


def test_ref_fraction_without_regression():
    h = dict(verdict="NOT_REPAIRED", target_classes={"a": "passed", "b": "failed", "c": "passed", "d": "failed"}, regression_count=0)
    assert rx.ref_of_attempt(h) == 0.5


def test_ref_zero_with_regression_or_no_targets():
    assert rx.ref_of_attempt(dict(verdict="NOT_REPAIRED", target_classes={"a": "passed"}, regression_count=2)) == 0.0
    assert rx.ref_of_attempt(dict(verdict="NOT_REPAIRED", target_classes={})) == 0.0
    assert rx.ref_of_attempt(None) is None


# ---------- trial row from fake pipeline + harness records ----------
def _write(root, rel, obj):
    p = os.path.join(root, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(obj, open(p, "w", encoding="utf-8"))


def _fake_trial(root, final, attempts):
    tl = rx.trial_label("t", "D", 1)
    recs = []
    for i, (verdict, h, usage) in enumerate(attempts, 1):
        at = dict(attempt=i, verdict=verdict, llm=dict(usage=usage, model_served="m-1"))
        if h is not None:
            rel = f"harness/runs/{tl}__attempt{i}/case7.json"; _write(root, rel, h); at["harness_result"] = rel
        if verdict == "FILE_REQUEST":
            at["requested"] = ["src/X.java"]
        recs.append(at)
    _write(root, f"pipeline/runs/{tl}/case7.json", dict(case=7, preset="D", final_verdict=final, attempts=recs,
                                                         attempts_used=len(recs), max_attempts=5,
                                                         file_requests_used=sum(a[0] == "FILE_REQUEST" for a in attempts),
                                                         kb_sha256="abc", model="m", provider="gemini",
                                                         retrieved=[dict(case=3), dict(case=9)]))


def test_trial_row_sums_tokens_cost_and_best_ref(tmp_path):
    u = lambda i, o, t: dict(input_tokens=i, output_tokens=o, thinking_tokens=t, cached_input_tokens=0)
    _fake_trial(str(tmp_path), "NOT_REPAIRED", [
        ("FILE_REQUEST", None, u(1000, 50, 100)),
        ("NOT_REPAIRED", dict(verdict="NOT_REPAIRED", target_classes={"a": "passed", "b": "failed"}, regression_count=0), u(2000, 300, 200)),
        ("NOT_REPAIRED", dict(verdict="NOT_REPAIRED", target_classes={"a": "passed", "b": "passed"}, regression_count=1), u(3000, 300, 0)),
    ])
    r = rx.trial_row(str(tmp_path), "t", "D", 1, 7, price_in=1.0, price_out=10.0)
    assert r["tokens"] == dict(input=6000, output=650, thinking=300, cached=0)
    assert r["cost_usd"] == pytest.approx((6000 * 1.0 + (650 + 300) * 10.0) / 1e6)   # thinking billed as output
    assert r["ref"] == 0.5 and not r["repaired"]          # the regression attempt does not count
    assert r["file_requests"] == 1 and r["retrieved"] == [3, 9] and r["model_served"] == ["m-1"]


def test_trial_row_repaired_and_no_prices(tmp_path):
    _fake_trial(str(tmp_path), "REPAIRED", [("REPAIRED", dict(verdict="REPAIRED", target_classes={}), dict(input_tokens=10, output_tokens=5))])
    r = rx.trial_row(str(tmp_path), "t", "D", 1, 7)
    assert r["repaired"] and r["ref"] == 1.0 and r["cost_usd"] is None


def test_claude_trial_accounts_for_cache_tokens(tmp_path):
    usage = dict(input_tokens=1000, output_tokens=200, cache_read_input_tokens=500, cache_creation_input_tokens=400)
    _fake_trial(str(tmp_path), "REPAIRED", [("REPAIRED", None, usage)])
    path = tmp_path / "pipeline/runs/t__D__t1/case7.json"
    rec = json.loads(path.read_text()); rec["provider"] = "claude"; path.write_text(json.dumps(rec))
    row = rx.trial_row(str(tmp_path), "t", "D", 1, 7, price_in=1.0, price_out=5.0)
    assert row["tokens"]["input"] == 1900
    assert row["cost_usd"] == pytest.approx((1000 + 500 * 0.1 + 400 * 1.25 + 200 * 5) / 1e6)


def test_load_rows_later_row_wins(tmp_path):
    p = tmp_path / "trials.jsonl"
    p.write_text(json.dumps(dict(case=1, condition="A", trial=1, final_verdict="INCONCLUSIVE")) + "\n\n"
                 + json.dumps(dict(case=1, condition="A", trial=1, final_verdict="REPAIRED")) + "\n", encoding="utf-8")
    assert rx.load_rows(str(p))[(1, "A", 1)]["final_verdict"] == "REPAIRED"


def test_budget_includes_superseded_trial_costs(tmp_path):
    p = tmp_path / "trials.jsonl"
    p.write_text('\n'.join(json.dumps(dict(cost_usd=cost)) for cost in (0.03, 0.06, None)), encoding="utf-8")
    assert rx.total_recorded_cost(str(p)) == pytest.approx(0.09)


def test_case_batches_cover_all_cases_without_overlap():
    cases = sorted(c['case'] for c in json.load(open(os.path.join(ROOT, 'fix_mining', 'cases.json'), encoding='utf-8')))
    batches = [rx.select_batch(cases, n) for n in range(1, 8)]
    assert all(len(batch) == 8 for batch in batches)
    assert [case for batch in batches for case in batch] == cases
    assert rx.select_batch(cases, None) == cases
    with pytest.raises(ValueError):
        rx.select_batch(cases, 8)


def test_not_done_verdicts_are_redone():
    for v in (None, "LLM_ERROR", "AWAITING_MANUAL_RESPONSE", "DRY_RUN"):
        assert v in rx.NOT_DONE
    for v in ("REPAIRED", "NOT_REPAIRED", "INCONCLUSIVE"):
        assert v not in rx.NOT_DONE


# ---------- statistics ----------
def test_holm_matches_hand_computation():
    adj = ag.holm([0.01, 0.04, 0.03, None])
    assert adj[0] == pytest.approx(0.03) and adj[2] == pytest.approx(0.06) and adj[1] == pytest.approx(0.06) and adj[3] is None


def test_mcnemar_exact():
    assert ag.mcnemar_exact(0, 0) == 1.0
    assert ag.mcnemar_exact(8, 0) == pytest.approx(2 * 0.5 ** 8)


def test_cochran_q_two_conditions_equals_mcnemar_chi2():
    table = [[1, 0]] * 6 + [[0, 1]] * 2 + [[1, 1]] * 5 + [[0, 0]] * 3
    q, df, _ = ag.cochran_q(table)
    assert df == 1 and q == pytest.approx((6 - 2) ** 2 / (6 + 2))


def test_cochran_q_no_variation():
    assert ag.cochran_q([[1, 1, 1], [0, 0, 0]])[0] == 0.0


def test_wilcoxon_all_equal_and_direction():
    assert ag.wilcoxon_ref([0.5, 1.0], [0.5, 1.0]) == (1.0, 0.0)
    p, r = ag.wilcoxon_ref([1, 1, 1, 1, 1, 1], [0, 0.2, 0.5, 0.1, 0, 0.3])
    assert r == 1.0 and p < 0.05


# ---------- summarize ----------
def _row(case, cond, trial, rep, ref=None):
    return dict(case=case, condition=cond, trial=trial, repaired=rep, ref=1.0 if rep else (ref or 0.0),
                final_verdict="REPAIRED" if rep else "NOT_REPAIRED", attempts_used=1, file_requests=0,
                tokens=dict(input=100, output=10, thinking=0), cost_usd=0.01)


def test_summarize_majority_any_mean_and_pairs():
    rows = []
    # case 1: A 1/3 repaired, D 3/3; case 2: A 0/3, D 2/3; case 3: both 0/3 (incomplete for C)
    for t, (a, d) in enumerate([(True, True), (False, True), (False, True)], 1):
        rows += [_row(1, "A", t, a), _row(1, "D", t, d)]
    for t, (a, d) in enumerate([(False, True), (False, True), (False, False)], 1):
        rows += [_row(2, "A", t, a, ref=0.5), _row(2, "D", t, d)]
    for t in (1, 2, 3):
        rows += [_row(3, "A", t, False), _row(3, "D", t, False)]
    s = ag.summarize(rows, {1: dict(mechanism="m1", group="g1"), 2: dict(mechanism="m1", group="g2")})
    A, D = s["conditions"]["A"], s["conditions"]["D"]
    assert A["bsr_majority"] == 0 and A["bsr_any"] == pytest.approx(1 / 3) and A["bsr_mean"] == pytest.approx(1 / 9)
    assert D["bsr_majority"] == pytest.approx(2 / 3) and D["bsr_mean"] == pytest.approx(5 / 9)
    assert A["ref_mean"] == pytest.approx(((1 + 0 + 0) / 3 + (0.5 * 3) / 3 + 0) / 3)
    (pair,) = s["paired"]["pairs"]
    assert pair["pair"] == "D vs A" and pair["b"] == 2 and pair["c"] == 0 and pair["cases"] == 3
    assert s["mechanisms"]["m1"]["D"] == "2/2" and s["mechanisms"]["unknown"]["A"] == "0/1"
    assert ag.to_markdown("x", s).startswith("# Experiment summary: x")


def test_summarize_drops_incomplete_cases_from_paired_tests():
    rows = [_row(1, "A", 1, False), _row(1, "D", 1, True), _row(2, "A", 1, False)]
    s = ag.summarize(rows, {})
    assert s["paired"]["pairs"][0]["cases"] == 1
    assert any("lack some condition" in n for n in s["notes"])


def test_planned_trials_exclude_infrastructure_failures_and_partial_cases():
    rows = [_row(1, c, t, True) for c in ("A", "D") for t in range(1, 4)]
    rows += [_row(2, "A", t, True) for t in range(1, 4)]
    rows += [_row(2, "D", 1, True), dict(_row(2, "D", 2, False), final_verdict="INCONCLUSIVE")]
    s = ag.summarize(rows, {}, expected_trials=3, expected_conditions=["A", "D"])
    assert s["conditions"]["A"]["cases"] == 2
    assert s["conditions"]["D"]["cases"] == 1
    assert s["paired"]["pairs"][0]["cases"] == 1
    assert any("infrastructure" in note for note in s["notes"])


def test_not_run_hidden_test_is_not_counted_as_verified():
    r = dict(_row(20, "A", 1, True), verified=None, hidden=dict(verdict="NOT_RUN"))
    a = ag.summarize([r], {})["conditions"]["A"]
    assert a["bsr_majority"] == 1.0 and a["verified_bsr_majority"] == 0.0
    assert a["hidden_not_run"] == 1


# ---------- hidden tests (level 2) ----------
def test_hidden_verdict_assertion_tests():
    assert rx.hidden_verdict(dict(LLM=dict(result="PASS"))) == "PASS"
    assert rx.hidden_verdict(dict(LLM=dict(result="FAIL"))) == "FAIL"
    assert rx.hidden_verdict(dict(LLM=dict(result="FIX_APPLY_FAILED"))) == "FAIL"
    assert rx.hidden_verdict(dict(LLM=dict(result="DID_NOT_RUN"))) == "NOT_RUN"


def test_hidden_verdict_differential_must_match_pre():
    pre = {"0": "a", "1": "b"}
    assert rx.hidden_verdict(dict(LLM=dict(result="PASS", observations={"0": "a", "1": "b"})), pre) == "PASS"
    assert rx.hidden_verdict(dict(LLM=dict(result="PASS", observations={"0": "a", "1": "B"})), pre) == "FAIL"


def test_run_hidden_skips_cases_without_hidden_tests_or_not_repaired(tmp_path):
    rec = dict(final_verdict="REPAIRED", attempts=[dict(verdict="REPAIRED", patch="x.patch")])
    assert rx.run_hidden(str(tmp_path), "l", "A", 1, 7, rec) is None          # no coverage/hidden_tests/case7
    (tmp_path / "coverage" / "hidden_tests" / "case7").mkdir(parents=True)
    assert rx.run_hidden(str(tmp_path), "l", "A", 1, 7, dict(rec, final_verdict="NOT_REPAIRED")) is None


def test_verified_bsr_counts_hidden_failures():
    rows = [dict(_row(1, "A", 1, True), verified=False, hidden=dict(verdict="FAIL")),
            dict(_row(2, "A", 1, True), verified=True, hidden=dict(verdict="PASS")),
            _row(3, "A", 1, True)]
    a = ag.summarize(rows, {})["conditions"]["A"]
    assert a["bsr_majority"] == 1.0 and a["verified_bsr_majority"] == pytest.approx(2 / 3)
    assert a["hidden_checked"] == 2 and a["hidden_failed"] == 1


def test_case70_hidden_failure_is_reported_but_not_counted():
    rows = [dict(_row(70, "A", 1, True), verified=False, hidden=dict(verdict="FAIL")),
            dict(_row(20, "A", 1, True), verified=False, hidden=dict(verdict="FAIL"))]
    a = ag.summarize(rows, {})["conditions"]["A"]
    assert a["hidden_failed"] == 2 and a["verified_bsr_majority"] == pytest.approx(0.5)
