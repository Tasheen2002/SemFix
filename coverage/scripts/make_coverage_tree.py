"""JaCoCo-style coverage tree in Excel: one sheet per case, project -> package -> class -> method, then the library.

Columns: instruction coverage in the three runs (old library, new library, new library + fix), and the instruction
counts of the run with the fix. Rows can be opened and closed with the +/- buttons on the left (Excel outline).
Methods that use the changed library feature, and library methods that changed, are marked in the Note column.
Input:  coverage/version_runs/case<N>/<VARIANT>/{project,library}.xml.gz, coverage/version_diff.json
Output: coverage/report/coverage_tree.xlsx
Usage:  python -I coverage/scripts/make_coverage_tree.py <root> --cases 12,163 | done
"""
import argparse, gzip, json, os, re, sys
import xml.etree.ElementTree as ET
from openpyxl import Workbook
from openpyxl.formatting.rule import DataBarRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.properties import Outline

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from version_diff import arg_types, short
from make_coverage_report import method_at

V = ("PRE", "BREAKING", "FIXED")
HEAD = ["Element", "Old library", "New library", "New + fix", "Covered instructions (fix)", "Missed instructions (fix)", "Total instructions (fix)", "Note"]
GREY, YELLOW, RED, BLUE = "F2F2F2", "FFF1CC", "F8D9D6", "E3E8EF"


def counts(path):
    """{(package, class, method label): (covered, missed)} for the INSTRUCTION counter."""
    out = {}
    root = ET.fromstring(re.sub(r"<!DOCTYPE[^>]*>", "", gzip.open(path, "rt", encoding="utf-8").read()))
    for pk in root.iter("package"):
        for c in pk.findall("class"):
            cls = c.get("name").replace("/", ".")
            for m in c.findall("method"):
                i = next((x for x in m.findall("counter") if x.get("type") == "INSTRUCTION"), None)
                if i is None: continue
                label = short((cls, m.get("name"), arg_types(m.get("desc")))).split(cls + ".", 1)[1]
                out[(pk.get("name").replace("/", "."), cls.split(".")[-1], label)] = (int(i.get("covered")), int(i.get("missed")))
    return out


def rows(data, title, notes):
    """Tree rows: (level, name, {variant: (covered, missed)}, note)."""
    keys = sorted(set().union(*data.values()))
    def total(sel):
        return {v: tuple(sum(data[v][k][j] for k in sel if k in data[v]) for j in (0, 1)) if any(k in data[v] for k in sel) else None for v in V}
    out = [(0, title, total(keys), "")]
    for pk in sorted({k[0] for k in keys}):
        pks = [k for k in keys if k[0] == pk]
        out.append((1, pk, total(pks), ""))
        for cl in sorted({k[1] for k in pks}):
            cls = [k for k in pks if k[1] == cl]
            out.append((2, cl, total(cls), ""))
            out += [(3, k[2], total([k]), notes.get((pk + "." + cl, k[2]), "")) for k in cls]
    return out


def write(ws, start, tree):
    r = start
    for lvl, name, t, note in tree:
        cov = [None if t[v] is None or sum(t[v]) == 0 else t[v][0] / sum(t[v]) for v in V]
        f = t["FIXED"] or (None, None)
        ws.append(["    " * lvl + name, *cov, f[0], f[1], None if f[0] is None else sum(f), note])
        row = ws[r]
        for c in row[1:4]: c.number_format = "0.0%"
        if lvl < 3: row[0].font = Font(bold=True)
        if lvl == 0:
            for c in row: c.fill = PatternFill("solid", fgColor=BLUE)
        if note:
            for c in row: c.fill = PatternFill("solid", fgColor=RED if note.startswith("Uses") else YELLOW)
        elif lvl == 3 and len({None if x is None else round(x, 4) for x in cov}) > 1:
            for c in row[1:4]: c.fill = PatternFill("solid", fgColor=GREY)
        if lvl:
            ws.row_dimensions[r].outline_level = lvl
            ws.row_dimensions[r].hidden = lvl > 1         # opened at package level; click + to see classes and methods
        r += 1
    return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("root"); ap.add_argument("--cases", required=True); a = ap.parse_args()
    P = lambda *x: os.path.join(a.root, *x)
    D = json.load(open(P("coverage", "version_diff.json"), encoding="utf-8"))
    T = json.load(open(P("coverage", "report", "case_text.json"), encoding="utf-8"))
    runs = P("coverage", "version_runs")
    slugs = {c["case"]: c["slug"] for c in json.load(open(P("fix_mining", "cases.json"), encoding="utf-8"))}
    todo = sorted(int(n) for n in a.cases.split(",")) if a.cases != "done" else sorted(
        int(d[4:]) for d in os.listdir(runs) if d.startswith("case") and all(os.path.exists(os.path.join(runs, d, v, "project.xml.gz")) for v in V) and d[4:] in D)
    wb = Workbook(); summary = wb.active; summary.title = "Summary"
    summary.append(["Case", "Project", "Library update", "Old library", "New library", "New + fix", "Tests passing: old", "Tests passing: new", "Tests passing: fix", "Sheet"])
    for n in todo:
        d, t = D[str(n)], dict(T.get(str(n), {}))
        t.setdefault("project", slugs[n])
        notes = {}                                       # (class, method) -> note, for methods holding a reviewed place
        for p in d["places"]:
            m = method_at(os.path.join(runs, f"case{n}", "PRE", "project.xml.gz"), p["path"], int(p["place"].split(":")[1]))
            if m:
                cls = m[:m.index("(")].rsplit(".", 1)[0]; key = (cls, m[len(cls) + 1:])
                notes[key] = (notes[key] + ", " if key in notes else "Uses the changed library feature: line ") + p["place"].split(":")[1]
        lib = {}
        status = {"changed": "Changed in the new version", "added": "New in the new version", "removed": "Removed in the new version"}
        for m in d["library"]["methods"]:
            if m["status"] in status:
                cls = m["method"][:m["method"].index("(")].rsplit(".", 1)[0]
                lib[(cls, m["method"][len(cls) + 1:])] = status[m["status"]]
        proj = {v: counts(os.path.join(runs, f"case{n}", v, "project.xml.gz")) for v in V}
        libc = {v: counts(os.path.join(runs, f"case{n}", v, "library.xml.gz")) for v in V}
        name = f"Case {n}"; ws = wb.create_sheet(name)
        r = d["runs"]; lib_name = t.get("library") or r["FIXED"]["library"].split(":")[1]
        ws.append([f"Case {n}: {t.get('project', '')}  |  {lib_name} {r['PRE']['library'].split(':')[-1]} -> {r['BREAKING']['library'].split(':')[-1]}"
                   f"  |  fix uses {r['FIXED']['library'].split(':')[-1]}"]); ws["A1"].font = Font(bold=True, size=13)
        ws.append(["Red rows: methods that use the changed library feature. Yellow rows: library methods that changed. Grey cells: coverage differs between runs. Click + on the left to open a package or class."])
        ws.append([]); ws.append(HEAD)
        for c in ws[4]: c.font = Font(bold=True); c.fill = PatternFill("solid", fgColor=BLUE); c.alignment = Alignment(wrap_text=True, vertical="top")
        end = write(ws, 5, rows(proj, "Project (main code)", notes))
        end = write(ws, end, rows(libc, f"Library: {lib_name}", lib))
        rule = DataBarRule(start_type="num", start_value=0, end_type="num", end_value=1, color="63BE7B", showValue=True)
        ws.conditional_formatting.add(f"B5:D{end - 1}", rule)
        for col, w in zip("ABCDEFGH", (70, 13, 13, 13, 14, 14, 14, 45)): ws.column_dimensions[col].width = w
        ws.freeze_panes = "B5"; ws.sheet_properties.outlinePr = Outline(summaryBelow=False)
        tp = lambda v: f"{r[v]['tests'] - r[v]['failures'] - r[v]['errors']} of {r[v]['tests']}"
        tot = d["project"]["totals"]
        summary.append([n, t.get("project", ""), f"{lib_name} {r['PRE']['library'].split(':')[-1]} -> {r['BREAKING']['library'].split(':')[-1]}",
                        *(tot[v]["instructions"] for v in V), *(tp(v) for v in V), name])
        c = summary.cell(summary.max_row, 10); c.hyperlink = f"#'{name}'!A1"; c.font = Font(color="0563C1", underline="single")
    for c in summary[1]: c.font = Font(bold=True); c.fill = PatternFill("solid", fgColor=BLUE); c.alignment = Alignment(wrap_text=True, vertical="top")
    for row in summary.iter_rows(min_row=2):
        for c in row[3:6]: c.number_format = "0.0%"
    for col, w in zip("ABCDEFGHIJ", (7, 26, 34, 12, 12, 12, 13, 13, 13, 10)): summary.column_dimensions[col].width = w
    summary.freeze_panes = "A2"
    out = P("coverage", "report", "coverage_tree.xlsx"); wb.save(out); print(out, todo)


if __name__ == "__main__":
    main()
