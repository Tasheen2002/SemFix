"""Build the human-check sheet for the coverage deep check (opens in Excel).

Every judgement the AI made by reading code becomes one row, with the code, the evidence and empty columns for the
reviewer. Rows:
  SITE     each reviewed main-code site (coverage/site_review.json), with its coverage from deep_check.json
  EXTRA    each judged group of lines from the second search (coverage/second_search_review.json)
  VERDICT  the case verdict of every non-global case (global cases rest on a measured mechanism, not on judgement)
The reviewer fills `agree (Y/N)` and `reviewer comment`. Rows the reviewer disagrees with are re-examined.
Output: coverage/human_check_sheet.csv (UTF-8 with BOM, so Excel shows the characters correctly)
Usage:  python -I coverage/scripts/make_check_sheet.py <root>
"""
import csv, json, os, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
P = lambda *x: os.path.join(ROOT, *x)


def main():
    deep = json.load(open(P("coverage", "deep_check.json"), encoding="utf-8"))
    deep = {str(x["case"]): x for x in (deep if isinstance(deep, list) else deep.values())}
    review = json.load(open(P("coverage", "site_review.json"), encoding="utf-8"))
    extra = json.load(open(P("coverage", "second_search_review.json"), encoding="utf-8"))
    hidden = json.load(open(P("coverage", "hidden_tests", "results.json"), encoding="utf-8"))
    rows = []

    def hidden_note(case):
        h = hidden.get(case)
        if not h:
            return ""
        s = f"hidden test {', '.join(h['tests'])}: PRE {h['PRE']['result']}, BREAKING {h['BREAKING']['result']}, FIXED {h['FIXED']['result']}"
        if "differs_from_PRE" in h.get("BREAKING", {}):
            s += f"; outputs differing from PRE: BREAKING {len(h['BREAKING']['differs_from_PRE'])}, FIXED {len(h['FIXED']['differs_from_PRE'])}"
        return s

    for case in sorted((k for k in review if not k.startswith("_")), key=int):
        d = deep.get(case, {})
        sites = {f"{s['path']}:{s['line']}": s for s in d.get("main_sites", [])}
        for site, (status, reason) in review[case].items():
            s = sites.get(site, {})
            rows.append(dict(id=f"S{len(rows) + 1}", kind="SITE", case=case, project=d.get("project", ""), where=site,
                             code=s.get("text", ""), ai_judgement=status, ai_reason=reason,
                             evidence="; ".join(x for x in (f"coverage: {s['coverage']}" if s.get("coverage") else "",
                                                             hidden_note(case)) if x)))
    for case, items in extra.items():
        if case.startswith("_") or case == "summary":
            continue
        for where, (status, reason) in items.items():
            rows.append(dict(id=f"E{len(rows) + 1}", kind="EXTRA", case=case, project="", where=where, code="",
                             ai_judgement=status, ai_reason=reason, evidence=hidden_note(case) if case.isdigit() else ""))
    for case, d in sorted(deep.items(), key=lambda x: int(x[0])):
        if d["scope"] == "global":
            continue
        rows.append(dict(id=f"V{len(rows) + 1}", kind="VERDICT", case=case, project=d["project"], where=f"scope: {d['scope']}",
                         code="", ai_judgement=d["verdict"], ai_reason="; ".join(d.get("notes") or []) if isinstance(d.get("notes"), list) else (d.get("notes") or ""),
                         evidence="; ".join(x for x in (f"project line coverage {d['project_line_coverage']:.0%}" if d.get("project_line_coverage") is not None else "",
                                                         hidden_note(case)) if x)))
    second = json.load(open(P("coverage", "second_ai_check.json"), encoding="utf-8"))
    for r in rows:
        r["second AI check (not human)"], r["second AI note"] = second.get(r["id"], ["", ""])
        r["agree (Y/N)"] = ""; r["reviewer comment"] = ""
    with open(P("coverage", "human_check_sheet.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    kinds = {k: sum(r["kind"] == k for r in rows) for k in ("SITE", "EXTRA", "VERDICT")}
    print(f"{len(rows)} rows {kinds} -> coverage/human_check_sheet.csv")


if __name__ == "__main__":
    main()
