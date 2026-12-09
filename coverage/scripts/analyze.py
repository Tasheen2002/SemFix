"""Steps 3-4 of the coverage deep check: mechanism check + per-case verdict.

Combines, per case:
  affected sites   coverage/affected_sites.json (step 1)
  site judgements  coverage/site_review.json (main-code sites of LOCAL / TEST_ONLY fixes)
  coverage         coverage/runs/case<N>.jacoco.xml (step 2; optional: without it the check is static only)
  harness          harness/runs/frozen_fixes_v2/case<N>.json (the authoritative REPAIRED verdict)
  mechanism        SLF4J: NOP / no-provider fallback lines in the BREAKING log vs the fixed run's log
                   version fixes: the resolved version of the updated dependency (harness dependency:tree)
                   Mockito: the MockMaker file is in the module whose tests failed

Deep-check verdicts:
  VERIFIED_GLOBAL            global fix, harness REPAIRED, mechanism evidence present (whole program affected)
  VERIFIED_MODULE            module-scoped fix (Mockito) whose module holds every failing test; other modules'
                             mocks run under the new default and their tests pass
  VERIFIED_LOCAL             every affected main site is fixed, not affected, or accepted new behaviour
  PARTIALLY_VERIFIED         some affected sites are `unclear` (coverage says whether tests even execute them; executed
                             is not the same as tested with the triggering input) -> hidden-test candidates
  PRODUCTION_STILL_AFFECTED  at least one main site still shows the breaking behaviour (tests pass anyway)
  NEEDS_REVIEW               evidence missing or contradictory
Output: coverage/deep_check.json, coverage/deep_check_summary.csv
Usage:  python -I coverage/scripts/analyze.py <root>
"""
import csv, json, os, re, sys
import xml.etree.ElementTree as ET

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
P = lambda *x: os.path.join(ROOT, *x)
SLF4J_FALLBACK = re.compile(r"No SLF4J providers were found|Defaulting to no-operation \(NOP\) logger|NOPLogger|"
                            r"Failed to load class \"org\.slf4j\.impl\.StaticLoggerBinder\"|Ignoring binding found at")


def read(p):
    if not p or not os.path.exists(p):
        return None
    raw = open(p, "rb").read()
    return raw.decode("utf-16", "replace") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-8", "replace")


def jacoco_lines(xml_path):
    """{'pkg/path/File.java': {line: covered_instructions}} and totals."""
    if not xml_path or not os.path.exists(xml_path):
        return None, None
    lines, tot, cov = {}, 0, 0
    for _, el in ET.iterparse(xml_path, events=("end",)):
        if el.tag == "sourcefile":
            pkg = el.get("_pkg", "")
            d = {}
            for ln in el.findall("line"):
                ci = int(ln.get("ci")); d[int(ln.get("nr"))] = ci
                tot += 1; cov += ci > 0
            lines[el.get("name")] = lines.get(el.get("name"), []) + [(pkg, d)]
        elif el.tag == "package":
            for sf in el.findall("sourcefile"):
                pass
    return lines, (cov, tot)


def jacoco_index(xml_path):
    if not xml_path or not os.path.exists(xml_path):
        return None, None
    idx, tot, cov = {}, 0, 0
    tree = ET.parse(xml_path)
    for pkg in tree.getroot().iter("package"):
        for sf in pkg.findall("sourcefile"):
            d = {int(l.get("nr")): int(l.get("ci")) for l in sf.findall("line")}
            idx[f"{pkg.get('name')}/{sf.get('name')}"] = d
            tot += len(d); cov += sum(1 for v in d.values() if v > 0)
    return idx, (cov, tot)


def src_key(path):
    m = re.search(r"src/main/java/(.+\.java)$", path)
    return m.group(1) if m else None


def site_coverage(idx, path, line):
    if not path.endswith(".java"):
        return "not_java"
    if idx is None:
        return "no_report"
    k = src_key(path)
    if k is None:
        return "not_main_java"
    if k not in idx:
        return "class_not_loaded"
    d = idx[k]
    if line not in d:
        return "not_executable"
    return "covered" if d[line] > 0 else "not_covered"


def main():
    sites = json.load(open(P("coverage", "affected_sites.json"), encoding="utf-8"))
    review = json.load(open(P("coverage", "site_review.json"), encoding="utf-8"))
    cls = {r["case_id"]: r for r in csv.DictReader(open(P("results", "behavioral_classification.csv"), encoding="utf-8"))}
    cases = {c["case"]: c for c in json.load(open(P("fix_mining", "cases.json"), encoding="utf-8"))}
    out, rows = {}, []
    for ns, rec in sorted(sites.items(), key=lambda t: int(t[0])):
        n = int(ns); c = cases[n]
        h = json.load(open(P("harness", "runs", "frozen_fixes_v2", f"case{n}.json"), encoding="utf-8"))
        run_p = P("coverage", "runs", f"case{n}.json")
        run = json.load(open(run_p, encoding="utf-8")) if os.path.exists(run_p) else None
        idx, totals = jacoco_index(P(run["xml"])) if run and run.get("xml") else (None, None)
        notes, mech = [], {}

        # site coverage + review
        rv = review.get(ns, {})
        main_sites = []
        for s in rec["sites"]:
            if s["side"] != "main":
                continue
            line = s["new_line"] or s["line"]
            st = rv.get(f"{s['path']}:{s['line']}", [None, None])
            main_sites.append(dict(path=s["path"], line=s["line"], text=s["text"], coverage=site_coverage(idx, s["path"], line),
                                   review=st[0], review_reason=st[1]))
        fix_lines = {p: ls for p, ls in rec["fix_added_lines"].items() if p.endswith(".java") and "/src/main/" in "/" + p}
        fix_cov = []
        for p, ls in fix_lines.items():
            for l in ls:
                fix_cov.append(site_coverage(idx, p, l))

        # mechanism evidence
        if rec["group"].endswith("org.slf4j:slf4j-api"):
            brk = read(P(cls[c["id"]]["breaking_log"])) or ""
            fixed_log = read(P("coverage", "runs", f"case{n}.log")) if run else None
            src = "coverage run"
            if fixed_log is None:
                ref = "reference" if os.path.exists(P("fix_mining", "fixes_v1.0", "logs", "reference", f"case{n}_fixed.log")) else "researcher_written"
                fixed_log = read(P("fix_mining", "fixes_v1.0", "logs", ref, f"case{n}_fixed.log")) or ""
                src = f"fixes_v1.0 validation log ({ref})"
            mech = dict(kind="slf4j_fallback_lines", breaking=len(SLF4J_FALLBACK.findall(brk)),
                        fixed=len(SLF4J_FALLBACK.findall(fixed_log)), fixed_log_source=src)
            mech["ok"] = mech["fixed"] == 0
        elif rec["scope"] == "global":
            mech = dict(kind="resolved_version", dependency=h.get("dependency"), case_new_version=h.get("new_version"),
                        resolved=h.get("resolved_versions"), ok=h.get("checks", {}).get("UPDATE_KEPT") is True)
        elif rec["scope"] == "module":
            mech = dict(kind="mockmaker_module", fix_files=rec["fix_files"], module_of_fix=rec["module_of_fix"],
                        mock_sites_outside_module=rec.get("sites_outside_fixed_module", 0),
                        ok=any(f.startswith(rec["module_of_fix"] + "/") and f.endswith("org.mockito.plugins.MockMaker") for f in rec["fix_files"]))

        # coverage run consistency
        run_ok = None
        if run:
            b = run["build"]
            run_ok = b["status"] == "SUCCESS" and b["maven_exit"] == "0" and b["failures"] == 0 and b["errors"] == 0
            if not run_ok:
                notes.append(f"coverage run differs from the harness: {b['status']} exit={b['maven_exit']} F={b['failures']} E={b['errors']}")

        # verdict
        st = [s["review"] for s in main_sites]
        if h["verdict"] != "REPAIRED":
            v = "NEEDS_REVIEW"; notes.append(f"harness verdict {h['verdict']}")
        elif rec["scope"] == "global":
            v = "VERIFIED_GLOBAL" if mech.get("ok") else "NEEDS_REVIEW"
        elif rec["scope"] == "module":
            v = "VERIFIED_MODULE" if mech.get("ok") else "NEEDS_REVIEW"
        elif any(x is None for x in st):
            v = "NEEDS_REVIEW"; notes.append("main sites without a review entry: " + ", ".join(f"{s['path'].split('/')[-1]}:{s['line']}" for s in main_sites if s["review"] is None))
        elif "affected_unfixed" in st:
            v = "PRODUCTION_STILL_AFFECTED"
        elif "unclear" in st:
            # executed is not the same as tested with the input that triggers the new behaviour
            v = "PARTIALLY_VERIFIED"
        else:
            v = "VERIFIED_LOCAL"
        if run is None:
            notes.append("no coverage run yet (static check only)")

        cnt = lambda key, val: sum(1 for s in main_sites if s[key] == val)
        out[n] = dict(case=n, project=c["slug"], group=rec["group"], scope=rec["scope"], harness=h["verdict"], verdict=v,
                      mechanism=mech, coverage_run=run and dict(status=run["build"], xml=run.get("xml")),
                      project_line_coverage=None if not totals else round(totals[0] / totals[1], 4) if totals[1] else None,
                      fix_main_java_lines=len(fix_cov), fix_lines_covered=fix_cov.count("covered"),
                      main_sites=main_sites, notes=notes)
        rows.append(dict(case=n, project=c["slug"], scope=rec["scope"], verdict=v, harness=h["verdict"],
                         mechanism_ok=mech.get("ok", ""), mechanism=json.dumps({k: v_ for k, v_ in mech.items() if k not in ("ok",)}),
                         main_sites=len(main_sites), sites_covered=cnt("coverage", "covered"), sites_not_covered=cnt("coverage", "not_covered"),
                         affected_unfixed=st.count("affected_unfixed"), unclear=st.count("unclear"),
                         fix_lines=len(fix_cov), fix_lines_covered=fix_cov.count("covered"),
                         project_line_coverage=out[n]["project_line_coverage"] or "", coverage_run_ok="" if run_ok is None else run_ok,
                         notes=" | ".join(notes)))
    json.dump(out, open(P("coverage", "deep_check.json"), "w", encoding="utf-8"), indent=1)
    with open(P("coverage", "deep_check_summary.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    from collections import Counter
    print(Counter(r["verdict"] for r in rows))


if __name__ == "__main__":
    main()
