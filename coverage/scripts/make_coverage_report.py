"""Build the coverage evidence files from coverage/version_diff.json (made by version_diff.py).

Output: coverage/report/coverage_evidence.docx (readable report) and coverage_evidence.xlsx (every method).
Every number comes from the JSON files; only the explanations come from coverage/report/case_text.json.
Usage:  python -I coverage/scripts/make_coverage_report.py <root> --cases 13,20,70
"""
import argparse, gzip, json, os, re, sys
import xml.etree.ElementTree as ET
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from version_diff import arg_types, short

V = ("PRE", "BREAKING", "FIXED")
HEAD = ("Old library", "New library", "New + fix")
FILL = {"Supported": "DDEFE0", "Partly supported": "FFF1CC", "Not supported": "F8D9D6"}
JUDGE = {"fixed": "Repaired by the fix", "not_affected": "Not affected", "affected_unfixed": "Still broken after the fix",
         "unclear": "Fails only for undocumented input", "not_measured": "Not measured", "accepted_new_behaviour": "New behaviour accepted"}


def method_at(project_xml, path, line):
    """Name of the innermost method that contains this source line (the last method starting at or before it)."""
    src = path.split("src/main/java/")[-1]; pk_name, file = src.rsplit("/", 1)
    root = ET.fromstring(re.sub(r"<!DOCTYPE[^>]*>", "", gzip.open(project_xml, "rt", encoding="utf-8").read()))
    best = None
    for pk in root.iter("package"):
        if pk.get("name") != pk_name: continue
        for c in pk.findall("class"):
            if c.get("sourcefilename") != file: continue
            for m in c.findall("method"):
                if m.get("line") and int(m.get("line")) <= line and (best is None or int(m.get("line")) > best[0]):
                    best = (int(m.get("line")), short((c.get("name").replace("/", "."), m.get("name"), arg_types(m.get("desc")))))
    return best[1] if best else None                    # None: the module was not run


FAIL = re.compile(r"^(?:\[ERROR\] )?(\S+)\s+Time elapsed: [\d.,]+ s(?:ec)?\s+<<< (?:FAILURE|ERROR)!", re.M)


def failing(log_path):
    """Test methods (Class.method) that failed or stopped with an error in one run."""
    out = set()
    for x in FAIL.findall(gzip.open(log_path, "rt", encoding="utf-8", errors="replace").read()):
        m = re.match(r"([\w$]+)\(([\w.$]+)\)$", x)
        name = f"{m[2]}.{m[1]}" if m else x
        parts = name.split(".")
        out.add(".".join(parts[-2:]) if parts[-1][:1].islower() else parts[-1])
    return out


def load(a):
    P = lambda *x: os.path.join(a.root, *x)
    read = lambda *x: json.load(open(P(*x), encoding="utf-8"))
    D, T, H = read("coverage", "version_diff.json"), read("coverage", "report", "case_text.json"), read("coverage", "hidden_tests", "results.json")
    deep = read("coverage", "deep_check.json")
    cases = []
    for n in a.cases.split(","):
        d = D[n]; pm = {m["method"]: m for m in d["project"]["methods"]}
        for p in d["places"]:
            m = method_at(P("coverage", "version_runs", f"case{n}", "PRE", "project.xml.gz"), p["path"], int(p["place"].split(":")[1]))
            java = p["path"].endswith(".java")
            if not java: p["PRE"] = p["BREAKING"] = p["FIXED"] = None
            p["method"] = m or (f"{p['place'].split('.java')[0]} (line not measured)" if java else f"{p['place'].split(':')[0]} (not Java code)"); p["cov"] = {v: pm[m][v] if m else None for v in V}
            if p["place"] in T[n].get("places", {}): p["judgement"], p["reason"] = T[n]["places"][p["place"]]
            elif not p["judgement"] and deep[n]["scope"] in ("global", "module"):
                p["judgement"], p["reason"] = "fixed", "The fix is a dependency or configuration change, so it applies to this line too."
        groups = {}
        for p in d["places"]: groups.setdefault(p["method"], []).append(p)
        logs = {v: P("coverage", "version_runs", f"case{n}", v, "run.log.gz") for v in V}
        fails = {v: failing(logs[v]) for v in V}
        warn = {v: T[n]["warn"] in gzip.open(logs[v], "rt", encoding="utf-8", errors="replace").read() for v in V} if T[n].get("warn") else None
        cases.append(dict(n=n, d=d, t=T[n], groups=groups, hidden=H.get(n, {}) if H.get(n, {}).get("tests") else {}, fails=fails, warn=warn,
                          lib=[m for m in d["library"]["methods"] if m["status"] != "same" and T[n].get("lib") and re.search(T[n]["lib"], m["method"])]))
    return cases


pct = lambda x: "–" if x is None else f"{100 * x:.1f}".rstrip("0").rstrip(".") + "%"
simple = lambda m: m if "(line not" in m or "(not Java" in m else ".".join(m.split("(")[0].split(".")[-2:]) + "()"
passed = lambda r: r["tests"] - r["failures"] - r["errors"]
ran = lambda c, v: sum(p[v] is True for p in c["d"]["places"])
java_places = lambda c: [p for p in c["d"]["places"] if p["path"].endswith(".java")]


def places_cell(c):
    j, other = java_places(c), len(c["d"]["places"]) - len(java_places(c))
    if not c["d"]["places"]: return "none in main code"
    return (f"{ran(c, 'FIXED')} of {len(j)}" if j else "no Java lines") + (f" (+{other} in other files)" if other else "")


def join(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def hidden_text(c, v):
    h = c["hidden"].get(v)
    if not h: return "–"
    base = c["hidden"]["PRE"].get("observations")
    if base:                                          # a comparing test: it passes or fails by matching the old version
        obs = h.get("observations", {})
        return f"{sum(obs.get(k) == x for k, x in base.items())} of {len(base)} inputs as before"
    per = h.get("per_class") or {}
    if len(c["hidden"]["tests"]) > 1 and per:
        return f"{sum(x == 'PASS' for x in per.values())} of {len(per)} pass"
    return "Pass" if h["result"] == "PASS" else "Fail"


# ---------------------------------------------------------------- Word
def shade(cell, colour):
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), colour)
    cell._tc.get_or_add_tcPr().append(s)


def table(doc, head, rows, widths, fills=None, center=()):
    t = doc.add_table(rows=1, cols=len(head)); t.style = "Table Grid"; t.autofit = False; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, w in enumerate(widths): t.columns[i].width = Cm(w)
    for r, vals in enumerate([head] + rows):
        row = t.rows[0] if r == 0 else t.add_row()
        pr = row._tr.get_or_add_trPr(); pr.append(OxmlElement("w:cantSplit"))
        if r == 0: pr.append(OxmlElement("w:tblHeader"))
        for i, x in enumerate(vals):
            c = row.cells[i]; c.width = Cm(widths[i]); p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(2); p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.keep_with_next = r < len(rows)
            if i in center: p.alignment = 1
            run = p.add_run(str(x)); run.font.size = Pt(9.5); run.bold = r == 0
            if r == 0: shade(c, "E3E8EF")
            elif fills and fills(r - 1, i): shade(c, fills(r - 1, i))
    g = doc.add_paragraph().paragraph_format; g.space_after = Pt(0); g.line_spacing = Pt(8)


def build_word(cases, out, excel):
    doc = Document(); s = doc.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = s.right_margin = Cm(2); s.top_margin = s.bottom_margin = Cm(2)
    for name, size, before, after in (("Normal", 11, 0, 6), ("Title", 22, 0, 6), ("Heading 1", 15, 14, 6), ("Heading 2", 12, 10, 4)):
        st = doc.styles[name]; st.font.name = "Calibri"; st.font.size = Pt(size)
        rf = st.element.get_or_add_rPr().get_or_add_rFonts()
        for k in list(rf.attrib):
            if "Theme" in k: del rf.attrib[k]
        for k in ("ascii", "hAnsi", "eastAsia", "cs"): rf.set(qn("w:" + k), "Calibri")
        st.paragraph_format.space_before = Pt(before); st.paragraph_format.space_after = Pt(after)
        if name != "Normal":
            st.font.bold = True; st.font.color.rgb = RGBColor(0x1F, 0x2F, 0x46); st.paragraph_format.keep_with_next = True
    W = 17
    para = lambda text, **k: doc.add_paragraph(text, **k)

    def lead(label, text):
        p = doc.add_paragraph(); p.add_run(label + " ").bold = True; p.add_run(text); return p

    doc.add_paragraph("Code coverage evidence for the fixes", style="Title")
    by = lambda v: [c["n"] for c in cases if c["t"]["verdict"] == v]
    ref = lambda xs: ("Case " if len(xs) == 1 else "Cases ") + join(xs)
    para(f"BUMP behavioural cases: {len(cases)} case{'s' if len(cases) != 1 else ''}")
    say = {"Supported": "supports the fix in {k}", "Partly supported": "supports it only in part in {r}", "Not supported": "does not support it in {r}"}
    bits = [say[v].format(k=f"{len(by(v))} cases" if len(by(v)) > 3 else ref(by(v)).replace("Cases", "cases").replace("Case", "case"), r=ref(by(v))) for v in say if by(v)]
    if len(bits) > 1: bits[-1] = "and " + bits[-1]
    para("For each case, this report shows how much of the code affected by the library update is run by the project's tests, "
         "in three runs: with the old library, with the new library, and with the new library plus the fix. "
         "The evidence " + (", " if len(bits) > 2 else " ").join(bits) + ".")
    doc.add_heading("Results by type of break", 1)
    kinds = {}
    for c in cases: kinds.setdefault((c["t"]["functionality"], c["t"]["library"]), []).append(c)
    rows = []
    for (fn, lib), cs in kinds.items():
        for v in dict.fromkeys(c["t"]["verdict"] for c in cs):
            sub = [c for c in cs if c["t"]["verdict"] == v]
            rows.append((f"{fn} ({lib})", join(c["n"] for c in sub), f"{v}. {sub[0]['t']['why']}"))
    table(doc, ("What the update changed", "Cases", "Does the evidence support the fix?"), rows, (5.2, 4.2, 7.6),
          lambda r, i: FILL[rows[r][2].split(".")[0]] if i == 2 else None)
    doc.add_heading("Summary by case", 1)
    table(doc, ("Case", "Project", "Library update", "Places run by tests (with fix)", "Tests passing after fix", "Evidence"),
          [(f"{c['n']}", c["t"]["project"], f"{c['t']['library']} {c['t']['old']} → {c['t']['new']}",
            places_cell(c), f"{passed(c['d']['runs']['FIXED'])} of {c['d']['runs']['FIXED']['tests']}", c["t"]["verdict"]) for c in cases],
          (1.2, 4.0, 4.0, 2.6, 2.4, 2.8), lambda r, i: FILL[cases[r]["t"]["verdict"]] if i == 5 else None, (0, 3, 4))
    doc.add_heading("How the coverage was measured", 1)
    para("We ran each project's tests three times with JaCoCo 0.8.12" + (" (0.8.2 for " + ref(old) + ", where the newer version conflicts with the project's mocking library)" if (old := [c["n"] for c in cases if c["n"] in ("2", "18", "132")]) else "") + (". Some cases ran only part of the project; their sections say so." if any(c["t"].get("scope") for c in cases) else ", using the full test suite.") + " The three runs are:")
    for a, b in (("Old library:", "the project before the update."), ("New library:", "after the update, without a fix. This is where the tests break."),
                 ("New + fix:", "after the update, with the fix from our data set.")):
        p = doc.add_paragraph(style="List Bullet"); p.add_run(a + " ").bold = True; p.add_run(b); p.paragraph_format.space_after = Pt(2)
    para("A “place” is a line of the project's main code that uses the changed library function. Method coverage is the share of a method's bytecode instructions that the tests ran.").paragraph_format.space_before = Pt(6)
    para("Coverage shows that code was run. It does not show that the result was right. So each case also gives the test results, and the results of hidden tests: extra tests we wrote for this study that are not part of the project.")

    for c in cases:
        d, t = c["d"], c["t"]
        doc.add_heading(f"Case {c['n']}: {t['project']}", 1).paragraph_format.page_break_before = True
        p = lead("Conclusion:", f"{t['verdict']}. {t['reading']}")
        lead("What changed in the library:", f"{t['library']} {t['old']} → {t['new']}. {t['changed']}")
        lead("Fix:", t["fix"])
        doc.add_heading(f"Coverage of the changed functionality: {t['functionality'][0].lower() + t['functionality'][1:]}", 2)
        rows, info = [], []
        for m, ps in c["groups"].items():
            js = list(dict.fromkeys(JUDGE[x["judgement"]] for x in ps))
            rows.append((simple(m), ", ".join(x["place"].split(":")[1] for x in ps),
                         *(pct(ps[0]["cov"][v]) for v in V), "; ".join(js)))
            info.append([x["judgement"] for x in ps])
        col = {"fixed": "DDEFE0", "accepted_new_behaviour": "DDEFE0", "affected_unfixed": "F8D9D6", "unclear": "FFF1CC"}
        if rows:
            order = sorted(range(len(rows)), key=lambda i: (info[i][0] == "fixed", rows[i][0]))   # lines still affected first
            rows, info = [rows[i] for i in order], [info[i] for i in order]
            nrun, nj = sum(p["FIXED"] is True for p in d["places"]), len(java_places(c))
            other = len(d["places"]) - nj
            para((f"{nj} line{'s' if nj != 1 else ''} of the project's Java code use{'s' if nj == 1 else ''} the changed feature. The tests run {nrun} of these lines with the fix. " if nj else "")
                 + (f"{other} place{'s are' if other != 1 else ' is'} in other files, such as configuration or SQL files, which JaCoCo cannot measure. " if other else "")
                 + ("The percentages are the coverage of the whole method." if nj else ""))
            table(doc, ("Method that uses it", "Line") + HEAD + ("This line is",), rows[:12], (6.9, 1.2, 1.8, 1.8, 1.8, 3.5), lambda r, i: col.get(info[r][0]) if i == 5 else None, (1, 2, 3, 4))
            if len(rows) > 12: para(f"{len(rows) - 12} more methods are listed in the Excel file.")
        else:
            para("No line of the project's main code uses the changed feature directly.")
        if t.get("scope"): lead("Not covered:", t["scope"])
        more = [m for m in d["project"]["methods"] if len({m[v] for v in V}) > 1 and m["method"] not in c["groups"]]
        if more:
            doc.add_heading("Other project methods whose coverage changed", 2)
            table(doc, ("Method",) + HEAD, [(simple(m["method"]), *(pct(m[v]) for v in V)) for m in more[:8]], (9.5, 2.5, 2.5, 2.5), None, (1, 2, 3))
            if len(more) > 8: para(f"{len(more) - 8} more are in the Excel file.")
        doc.add_heading("Test results and overall coverage", 2)
        r, tt = d["runs"], d["project"]["totals"]
        rows = [("Project tests passing", *(f"{passed(r[v])} of {r[v]['tests']}" for v in V)),
                *([("Hidden test" + ("s" if len(c["hidden"]["tests"]) > 1 else "") + ": " + t["hidden"][0].lower() + t["hidden"][1:], *(hidden_text(c, v) for v in V))] if c["hidden"] and t.get("hidden") else []),
                *([("SLF4J warning “no provider found”", *("Printed" if c["warn"][v] else "Not printed" for v in V))] if c["warn"] else []),
                ("Project lines run", *(f"{tt[v]['lines_covered']:,} of {tt[v]['lines_total']:,} ({pct(tt[v]['lines_covered'] / tt[v]['lines_total'])})" for v in V)),
                ("Project methods run", *(f"{tt[v]['methods_run']:,} of {tt[v]['methods']:,} ({pct(tt[v]['methods_run'] / tt[v]['methods'])})" for v in V))]
        table(doc, ("",) + HEAD, rows, (5.9, 3.7, 3.7, 3.7), lambda q, i: "F8D9D6" if (m := re.match(r"(\d+) of (\d+) inputs", str(rows[q][i]))) and m[1] != m[2] or rows[q][i] == "Fail" or re.match("0 of", str(rows[q][i])) and q < 2 or q == 0 and i and r[V[i-1]]["errors"] + r[V[i-1]]["failures"] else None, (1, 2, 3))
        broke = sorted(c["fails"]["BREAKING"] - c["fails"]["PRE"])
        if broke:
            lead("Tests that fail without the fix:" if len(broke) > 1 else "Test that fails without the fix:", "; ".join(broke[:6]) + (f"; and {len(broke) - 6} more." if len(broke) > 6 else "."))
        other = sorted((c["fails"]["FIXED"] | c["fails"]["PRE"]) - set(broke))
        if other:
            lead("Other failing tests:", "; ".join(other) + ". " + t.get("other_fail", "These fail for reasons not related to the update; see the notes on flaky tests."))
        doc.add_heading("Library methods: old version compared with new", 2)
        L = d["library"]["counts"]
        table(doc, ("Compared with the old version", "Methods in library", "Run: old library", "Run: new library", "Run: new + fix"),
              [(lab, f"{L[k]['total']:,}", *("–" if (k == "added" and v == "PRE") or (k == "removed" and v != "PRE") else L[k][v] for v in V))
               for k, lab in (("same", "Same"), ("changed", "Changed"), ("added", "New"), ("removed", "Removed"))], (5, 3, 3, 3, 3), None, (1, 2, 3, 4))
        hit = [m for m in c["lib"] if any(m[v] for v in V)]
        if hit:
            lead("Library methods behind this break that the tests run:", "; ".join(
                f"{'.'.join(m['method'].split('(')[0].split('.')[-2:])}({m['method'].split('(', 1)[1]} ({'new' if m['status'] == 'added' else m['status']})" for m in hit[:10]) + (f"; and {len(hit) - 10} more." if len(hit) > 10 else "."))

    doc.add_heading("Limits of this evidence", 1)
    for x in ("A line that runs is not always checked by a test. For example, a test may run a line with only one kind of input.",
              "JaCoCo can mark a line as not run when an exception stops it part-way. A fall in coverage under “New library” can therefore mean “reached, but stopped by the error”.",
              "“Changed” library methods is an upper limit. It compares bytecode, and a newer compiler can change bytecode without changing what a method does.",
              "The choice of places, and whether each is affected, was decided by an AI model (Claude). The same model checked these decisions a second time. No person has checked them yet.",
              "Two runs were made at the same time to save time. A test that depends on timing or on random numbers can then fail by chance. This happened once each in Cases 9, 52 and 113. We repeated those runs one at a time and report the repeat. Only Case 52 failed again; its section explains why.",
              "In some SLF4J cases JaCoCo reports that 2 or 3 small SLF4J classes were loaded from another copy of the library. Their coverage is left out of the library counts."):
        p = doc.add_paragraph(x, style="List Bullet"); p.paragraph_format.space_after = Pt(3)
    para(f"The full lists of library methods, project methods and places are in {excel}.")
    f = s.footer.paragraphs[0]; f.alignment = 1
    for k, x in (("begin", None), (None, "PAGE"), ("end", None)):
        run = f.add_run(); e = OxmlElement("w:fldChar" if k else "w:instrText")
        if k: e.set(qn("w:fldCharType"), k)
        else: e.text = x
        run._r.append(e)
    doc.core_properties.title = "Code coverage evidence for the fixes"; doc.core_properties.author = ""
    doc.save(out)


# ---------------------------------------------------------------- Excel
def sheet(wb, name, head, rows, widths, pcts=(), wrap=()):
    ws = wb.create_sheet(name); ws.append(head)
    for r in rows: ws.append(r)
    for i, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = w
    for c in ws[1]:
        c.font = Font(bold=True); c.fill = PatternFill("solid", fgColor="E3E8EF"); c.alignment = Alignment(wrap_text=True, vertical="top")
    for row in ws.iter_rows(min_row=2):
        for c in row:
            if c.column in pcts: c.number_format = "0.0%"
            c.alignment = Alignment(wrap_text=c.column in wrap, vertical="top")
            f = {"Supported": "DDEFE0", "Partly supported": "FFF1CC", "Not supported": "F8D9D6"}.get(c.value)
            if f: c.fill = PatternFill("solid", fgColor=f)
    ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
    ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
    return ws


def build_excel(cases, out):
    wb = Workbook(); wb.remove(wb.active); yn = lambda x: "not in this version" if x is None else "yes" if x else "no"
    sheet(wb, "Summary", ["Case", "Project", "Library", "Old version", "New version", "Functionality changed", "Places using it", "Places run (new + fix)",
                          "Tests", "Passing: old library", "Passing: new library", "Passing: new + fix", "Lines run: old library", "Lines run: new library", "Lines run: new + fix",
                          "Hidden tests: new + fix", "Evidence supports the fix?", "Reason"],
          [[int(c["n"]), c["t"]["project"], c["t"]["library"], c["t"]["old"], c["t"]["new"], c["t"]["functionality"], len(c["d"]["places"]), ran(c, "FIXED"),
            c["d"]["runs"]["PRE"]["tests"], *(passed(c["d"]["runs"][v]) for v in V), *(c["d"]["project"]["totals"][v]["lines_covered"] / c["d"]["project"]["totals"][v]["lines_total"] for v in V),
            hidden_text(c, "FIXED"), c["t"]["verdict"], c["t"]["why"]] for c in cases],
          (7, 20, 13, 11, 11, 30, 10, 11, 8, 11, 11, 11, 11, 11, 11, 14, 18, 60), (13, 14, 15), (6, 18))
    sheet(wb, "Places", ["Case", "Place", "Method", "Code", "Line run: old library", "Line run: new library", "Line run: new + fix", "Method coverage: old library",
                         "Method coverage: new library", "Method coverage: new + fix", "Place is", "Reason"],
          [[int(c["n"]), p["place"], p["method"], p["code"], *("not measured" if p[v] is None else yn(p[v]) for v in V), *(p["cov"][v] for v in V), JUDGE[p["judgement"]], p["reason"]] for c in cases for p in c["d"]["places"]],
          (7, 36, 60, 55, 11, 11, 11, 12, 12, 12, 26, 80), (8, 9, 10), (3, 4, 12))
    sheet(wb, "Library methods", ["Case", "Library", "Method", "Compared with old version", "Run: old library", "Run: new library", "Run: new + fix"],
          [[int(c["n"]), c["t"]["library"], m["method"], {"added": "new"}.get(m["status"], m["status"]), *(yn(m[v]) for v in V)] for c in cases for m in c["d"]["library"]["methods"] if m["status"] != "same"],
          (7, 14, 105, 14, 18, 18, 18))
    sheet(wb, "Project methods", ["Case", "Project", "Method", "Coverage: old library", "Coverage: new library", "Coverage: new + fix", "Same in all three?"],
          [[int(c["n"]), c["t"]["project"], m["method"], *(m[v] for v in V), "yes" if m["PRE"] == m["BREAKING"] == m["FIXED"] else "no"] for c in cases for m in c["d"]["project"]["methods"]],
          (7, 20, 105, 13, 13, 13, 12), (4, 5, 6))
    sheet(wb, "Notes", ["Term", "Meaning"],
          [["Old library", "The project before the update."], ["New library", "After the update, without a fix."], ["New + fix", "After the update, with the fix from fixes v1.0."],
           ["Place", "A line of the project's main code that uses the changed library function."],
           ["Method coverage", "Share of the method's bytecode instructions that the tests ran (JaCoCo)."],
           ["Line run", "JaCoCo can say 'no' for a line that was reached but stopped by an exception."],
           ["changed", "The method's bytecode differs. A newer compiler alone can cause this, so it is an upper limit. Methods that are the same are not listed."],
           ["Hidden tests", "Extra tests written for this study; not part of the project."],
           ["Not checked yet", "The choice of places and the 'Place is' column were made with AI assistance and have not been checked by a person."]], (20, 110), (), (2,))
    wb.save(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("root"); ap.add_argument("--cases", required=True); ap.add_argument("--name", default="coverage_evidence"); a = ap.parse_args()
    cases = load(a); d = os.path.join(a.root, "coverage", "report")
    build_word(cases, os.path.join(d, a.name + ".docx"), a.name + ".xlsx"); build_excel(cases, os.path.join(d, a.name + ".xlsx"))
    for c in cases:
        print(c["n"], ran(c, "FIXED"), len(c["d"]["places"]), {simple(m): [p["cov"][v] for p in ps[:1] for v in V] for m, ps in c["groups"].items()}, [m["method"] for m in c["lib"]])
