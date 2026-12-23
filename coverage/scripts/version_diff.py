"""Compare the three coverage runs of a case (coverage/version_runs, made by version_coverage.py).

Library:  which methods differ between the old and the new jar (bytecode, with constant-pool numbers, offsets and jump
          targets removed), and which of them the project's tests executed (JaCoCo) in PRE, BREAKING and FIXED.
          A method can differ only because a newer compiler built the jar, so "changed" is an upper bound.
Project:  coverage of each project method in the three runs, and of each reviewed place that uses the changed feature.
Output:   coverage/version_diff.json
Usage:    python -I coverage/scripts/version_diff.py <root> --cases 13,20,70
"""
import argparse, gzip, json, os, re
import xml.etree.ElementTree as ET

VARIANTS = ("PRE", "BREAKING", "FIXED")
PRIM = dict(B="byte", C="char", D="double", F="float", I="int", J="long", S="short", Z="boolean", V="void")
# Places that use the changed feature: the actual calls (coverage/site_review.json lists constructors etc. as well)
PLACES = {20: [("ApplicationPreferenceModelSaver.java", 59), ("ChainsawTabbedPane.java", 173), ("MRUFileList.java", 101),
               ("MRUFileList.java", 107), ("LogPanel.java", 1966)]}


def arg_types(desc):
    out, inner = [], desc[1:desc.index(")")]
    for m in re.finditer(r"(\[*)(?:L([^;]+);|([BCDFIJSZ]))", inner):
        out.append((m.group(2).replace("/", ".") if m.group(2) else PRIM[m.group(3)]) + "[]" * len(m.group(1)))
    return tuple(out)


def parse_report(path):
    """({(class, method, args): (covered, missed) instructions}, {file: {line: covered?}})"""
    text = re.sub(r"<!DOCTYPE[^>]*>", "", gzip.open(path, "rt", encoding="utf-8").read())
    methods, lines = {}, {}
    for pk in ET.fromstring(text).iter("package"):
        for c in pk.findall("class"):
            for m in c.findall("method"):
                k = (c.get("name").replace("/", "."), m.get("name"), arg_types(m.get("desc")))
                i = next((x for x in m.findall("counter") if x.get("type") == "INSTRUCTION"), None)
                if i is not None:
                    methods[k] = (int(i.get("covered")), int(i.get("missed")))
        for s in pk.findall("sourcefile"):
            lines[pk.get("name") + "/" + s.get("name")] = {int(l.get("nr")): int(l.get("ci")) > 0 for l in s.findall("line")}
    return methods, lines


def erase(t):
    while "<" in t:
        t2 = re.sub(r"<[^<>]*>", "", t)
        if t2 == t:
            break
        t = t2
    return t.strip()


def parse_javap(path):
    """{(class, method, args): normalised body}"""
    out, cls, key, body = {}, None, None, []
    for l in gzip.open(path, "rt", encoding="utf-8"):
        l = l.rstrip()
        if l and not l.startswith(" "):
            m = re.search(r"\b(?:class|interface|enum) ([\w.$]+)", l)
            if m:
                cls = m.group(1)
            key = None; continue
        m = re.match(r"  (\S.*?)\((.*)\).*;$", l)
        if m and cls:
            name = erase(m.group(1)).split()[-1]
            args = tuple(x.strip().replace("...", "[]") for x in erase(m.group(2)).split(",") if x.strip())
            key = (cls, "<init>" if name == cls else name, args); out[key] = []; continue
        if l.strip() == "static {};" and cls:
            key = (cls, "<clinit>", ()); out[key] = []; continue
        m = re.match(r"\s+\d+: (\w+)\s*(.*)$", l)
        if m and key:
            op, rest = m.group(1), m.group(2)
            comment = rest.split("//", 1)[1].strip() if "//" in rest else ""
            if op in ("ldc_w",): op = "ldc"
            operand = comment or ("" if op.startswith(("if", "goto", "jsr")) else re.sub(r"#\d+(,\s*\d+)?", "", rest))
            out[key].append((op, re.sub(r"^#\d+:", "", operand)))
    return out


def short(k):
    return f"{k[0]}.{k[1]}({', '.join(a.split('.')[-1] for a in k[2])})"


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("root"); ap.add_argument("--cases", required=True)
    ap.add_argument("--reruns", help="directory containing complete replacement variant records")
    ap.add_argument("--out", help="separate analysis output path")
    a = ap.parse_args()
    P = lambda *x: os.path.join(a.root, *x)
    sites = json.load(open(P("coverage", "affected_sites.json"), encoding="utf-8"))
    review = json.load(open(P("coverage", "site_review.json"), encoding="utf-8"))
    out_path = a.out or P("coverage", "version_diff.json")
    out = json.load(open(out_path, encoding="utf-8")) if os.path.exists(out_path) else {}
    for n in map(int, a.cases.split(",")):
        def d(v, f):
            if a.reruns and os.path.exists(os.path.join(a.reruns, f"case{n}", v, "run.json")):
                return os.path.join(a.reruns, f"case{n}", v, f)
            return P("coverage", "version_runs", f"case{n}", v, f)
        runs = {v: json.load(open(d(v, "run.json"), encoding="utf-8")) for v in VARIANTS}
        library_usable = {v: not runs[v].get("problems") and runs[v].get("library_mismatch") == 0 for v in VARIANTS}
        lib = {v: parse_report(d(v, "library.xml.gz"))[0] for v in VARIANTS}
        proj = {v: parse_report(d(v, "project.xml.gz")) for v in VARIANTS}
        jp = {v: parse_javap(d(v, "javap.txt.gz")) for v in VARIANTS}
        cov = lambda m, k: None if k not in m else m[k][0] > 0
        rows = []
        for k in sorted(set(jp["PRE"]) | set(jp["FIXED"])):
            o, w = jp["PRE"].get(k), jp["FIXED"].get(k)
            status = "added" if o is None else "removed" if w is None else "same" if o == w else "changed"
            r = dict(method=short(k), cls=k[0], status=status, **{v: cov(lib[v], k) if library_usable[v] else None for v in VARIANTS})
            if any(k in lib[v] for v in VARIANTS):      # methods without code (abstract) have no coverage
                rows.append(r)
        unmatched = {v: sum(k not in jp[v] for k in lib[v]) for v in VARIANTS}
        count = lambda s, v=None: sum(r["status"] == s and (v is None or r[v] is True) for r in rows)
        pm = []
        for k in sorted(set().union(*(proj[v][0] for v in VARIANTS))):
            pm.append(dict(method=short(k), cls=k[0], **{v: (lambda c: None if c is None else round(c[0] / max(1, sum(c)), 4))(proj[v][0].get(k)) for v in VARIANTS}))
        def tot(v):
            c = sum(x[0] for x in proj[v][0].values()); m = sum(x[1] for x in proj[v][0].values())
            ls = [x for f in proj[v][1].values() for x in f.values()]
            return dict(instructions=c / (c + m), lines_covered=sum(ls), lines_total=len(ls), methods_run=sum(x[0] > 0 for x in proj[v][0].values()), methods=len(proj[v][0]))
        pl = []
        for s in sites[str(n)]["sites"]:
            if s["side"] != "main" or (n in PLACES and not any(s["path"].endswith("/" + f) and s["line"] == ln for f, ln in PLACES[n])):
                continue
            src = s["path"].split("src/main/java/")[-1]
            line = {v: (s["new_line"] or s["line"]) if v == "FIXED" else s["line"] for v in VARIANTS}
            j = review.get(str(n), {}).get(f"{s['path']}:{s['line']}", ["", ""])
            pl.append(dict(place=f"{src.split('/')[-1]}:{s['line']}", path=s["path"], code=s["text"], judgement=j[0], reason=j[1],
                           **{v: proj[v][1].get(src, {}).get(line[v]) for v in VARIANTS}))
        out[str(n)] = dict(case=n, runs=runs, library=dict(counts={s: dict(total=count(s), **{v: count(s, v) if library_usable[v] else None for v in VARIANTS}) for s in ("same", "changed", "added", "removed")},
                           coverage_usable=library_usable, unmatched=unmatched, methods=rows), project=dict(totals={v: tot(v) for v in VARIANTS}, methods=pm,
                           differs_pre_fixed=[m["method"] for m in pm if m["PRE"] != m["FIXED"]], differs_pre_breaking=[m["method"] for m in pm if m["PRE"] != m["BREAKING"]]), places=pl)
        x = out[str(n)]
        print(n, {v: (runs[v]["tests"], runs[v]["failures"], runs[v]["errors"]) for v in VARIANTS}, x["library"]["counts"], "unmatched", unmatched)
        print("  project", {v: {k: round(z, 3) for k, z in t.items()} for v, t in x["project"]["totals"].items()})
        print("  diff PRE/FIXED", len(x["project"]["differs_pre_fixed"]), x["project"]["differs_pre_fixed"][:8], "PRE/BREAKING", len(x["project"]["differs_pre_breaking"]), x["project"]["differs_pre_breaking"][:8])
        for p in pl: print("   ", p["place"], p["judgement"], p["PRE"], p["BREAKING"], p["FIXED"])
    json.dump(out, open(out_path, "w", encoding="utf-8", newline="\n"), indent=1)


if __name__ == "__main__":
    main()
