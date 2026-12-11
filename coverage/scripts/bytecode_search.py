"""Third, independent search for affected sites: in the COMPILED main code (bytecode), not in the source text.

Steps 1 and 2 search the source text. Text search can miss calls that only exist after compilation or that are
written indirectly: Lombok/annotation-generated code, lambdas and method references, inner/anonymous classes,
calls through a static import or a wildcard import. Here the BREAKING image compiles the main code, `javap -c -l -p`
disassembles every main class that refers to the updated library, and every call to a changed method is mapped
back to its source file and line through the line-number table. Each call is compared with the step-1 sites:

  in_step1   a step-1 site is within 3 lines
  candidate  a call to the changed API that step 1 did not list: read and judge

Not covered (stated as a limit): reflection, string-concatenation that calls toString() implicitly
(invokedynamic), and calls made inside other libraries on the project's behalf.
Only cases whose mechanism is a Java API call are searched (config/SQL/provider cases are not: see README).
Output: coverage/bytecode_search.json, coverage/bytecode_search_summary.csv, logs in coverage/bytecode_runs/
Usage:  python -I coverage/scripts/bytecode_search.py <root> [--cases 13,20,...]
"""
import argparse, csv, json, os, re, subprocess

# case -> (library package in JVM form, regex over "owner.method" of a call to the changed behaviour)
APIS = {
    13: ("org/apache/commons/io", r"org/apache/commons/io/FileUtils\.\w+"),
    20: ("com/thoughtworks/xstream", r"com/thoughtworks/xstream/XStream\.(fromXML|unmarshal|createObjectInputStream)"),
    53: ("org/codehaus/plexus/components/io", r"org/codehaus/plexus/components/io/[\w/$]+\.(isDirectory|isSymbolicLink)"),
    70: ("org/json", r"org/json/JSON(Object|Array)\.getString"),
    158: ("org/apache/http", r"(org/apache/http/client/HttpResponseException|com/github/sardine/impl/SardineException)\.(<init>|\"<init>\"|getMessage)"),
    163: ("net/minidev", r"net/minidev/json/(parser/JSONParser\.parse\w*|JSONValue\.parse\w*)"),
    168: ("net/minidev", r"net/minidev/json/(parser/JSONParser\.parse\w*|JSONValue\.parse\w*)"),
    181: ("org/jsoup", r"org/jsoup/(Jsoup\.clean|nodes/\w+\.(html|outerHtml|toString))"),
}
EXTRA = {163: " -pl json -am", 168: " -pl json -am"}

ap = argparse.ArgumentParser()
ap.add_argument("root"); ap.add_argument("--cases", default=",".join(map(str, APIS)))
a = ap.parse_args()
ROOT = a.root
P = lambda *x: os.path.join(ROOT, *x)
cases = {c["case"]: c for c in json.load(open(P("fix_mining", "cases.json"), encoding="utf-8"))}
step1 = json.load(open(P("coverage", "affected_sites.json"), encoding="utf-8"))
run_dir = P("coverage", "bytecode_runs"); os.makedirs(run_dir, exist_ok=True)


def docker(*x):
    return subprocess.run(["docker", *x], capture_output=True, text=True, encoding="utf-8", errors="replace")


def script(pkg, extra):
    return f"""exec 2>&1
mvn -B -q -DskipTests compile{extra} >/tmp/compile.log 2>&1; echo COMPILE_EXIT=$?
for d in $(find . -type d -path '*/target/classes' -not -path '*/test-classes*'); do
  find "$d" -name '*.class' | while read -r f; do      # no grep --include: BusyBox grep may lack it
    if grep -q '{pkg}' "$f"; then echo "=== CLASSFILE $f"; javap -c -l -p "$f" </dev/null; fi
  done
done
echo === END ===
"""


def parse(text, call_re):
    """[(source_file_suffix, line, call)] from javap -c -l -p output."""
    out, cls_file, pkg = [], None, ""
    calls, table = [], []                       # per method: [(offset, call)], [(start_pc, line)]

    def flush():
        for off, call in calls:
            line = max(((pc, ln) for pc, ln in table if pc <= off), default=(None, None))[1]
            out.append((f"{pkg}/{cls_file}" if pkg else cls_file, line, call))
        calls.clear(); table.clear()

    for l in text.splitlines():
        m = re.match(r'Compiled from "(.+)"', l)
        if m:
            flush(); cls_file = m.group(1); continue
        m = re.match(r"(?:public |private |protected |final |abstract |static |\w+ )*(?:class|interface|enum) ([\w.$]+)", l)
        if m and cls_file:
            pkg = "/".join(m.group(1).split(".")[:-1]); continue
        m = re.match(r"\s+(\d+): invoke\w+\s+#\d+(?:,\s*\d+)?\s+// \w*Method ([\w/$]+\.[\w<>\"$]+)", l)
        if m and re.search(call_re, m.group(2)):
            calls.append((int(m.group(1)), m.group(2))); continue
        m = re.match(r"\s+line (\d+): (\d+)", l)
        if m:
            table.append((int(m.group(2)), int(m.group(1)))); continue
        if re.match(r"  \S.*\(.*\).*;$", l) or re.match(r"  static \{\};", l):
            flush()                             # next method header
    flush()
    return out


results, rows = {}, []
for n in [int(x) for x in a.cases.split(",")]:
    c = cases[n]; pkg, call_re = APIS[n]
    img = f"ghcr.io/chains-project/breaking-updates:{c['id']}-breaking"
    had = bool(docker("images", "-q", img).stdout.strip())
    if not had:
        docker("pull", "-q", img)
    log = os.path.join(run_dir, f"case{n}.log")
    with open(log, "wb") as f:
        subprocess.run(["docker", "run", "--rm", "-i", "--name", f"bytecode-case{n}", "--entrypoint", "sh", img, "-c",
                        script(pkg, EXTRA.get(n, ""))], stdout=f, stderr=subprocess.STDOUT)
    if not had:
        docker("rmi", img)
    text = open(log, encoding="utf-8", errors="replace").read()
    calls = parse(text, call_re)
    n_classes, n_javap = text.count("=== CLASSFILE"), text.count("Compiled from")
    if not n_classes or n_javap < n_classes:     # nothing was disassembled: an infrastructure failure, NOT "no calls"
        print(f"case {n}: SEARCH FAILED (classes {n_classes}, disassembled {n_javap}); no result saved", text[-600:], flush=True)
        continue
    s1 = [(s["path"], s["line"]) for s in step1[str(n)]["sites"] if s["side"] == "main"]
    found = []
    for src, line, call in calls:
        match = [p for p, _ in s1 if p.endswith("/" + src) or p == src]
        near = line is not None and any((p.endswith("/" + src) or p == src) and abs(line - q) <= 3 for p, q in s1)
        found.append(dict(source=src, line=line, call=call, status="in_step1" if near else "candidate",
                          path=match[0] if match else None))
    s1_hit = {(p, q) for p, q in s1 if any(f["line"] is not None and (p.endswith("/" + f["source"]) or p == f["source"])
                                          and abs(f["line"] - q) <= 3 for f in found)}
    results[n] = dict(case=n, compile_ok="COMPILE_EXIT=0" in text, calls=found,
                      step1_sites_without_a_call=sorted(f"{p}:{q}" for p, q in set(s1) - s1_hit))
    rows.append(dict(case=n, project=c["slug"], compile_ok=results[n]["compile_ok"], calls=len(found),
                     in_step1=sum(f["status"] == "in_step1" for f in found),
                     candidates=sum(f["status"] == "candidate" for f in found),
                     step1_main_sites=len(s1), step1_sites_without_a_call=len(results[n]["step1_sites_without_a_call"])))
    print(rows[-1], flush=True)
    # keep the log small: drop the disassembly once parsed
    open(log, "w", encoding="utf-8").write(f"COMPILE_OK={results[n]['compile_ok']}\nCALLS={len(found)}\n"
                                           + "\n".join(l for l in text.splitlines() if l.startswith(("COMPILE_EXIT", "=== CLASSFILE"))))
prev = json.load(open(P("coverage", "bytecode_search.json"), encoding="utf-8")) if os.path.exists(P("coverage", "bytecode_search.json")) else {}
prev.update({str(k): v for k, v in results.items()})
if not prev:
    raise SystemExit("no results")
json.dump(prev, open(P("coverage", "bytecode_search.json"), "w", encoding="utf-8"), indent=1)
allrows = [dict(case=int(k), project=cases[int(k)]["slug"], compile_ok=v["compile_ok"], calls=len(v["calls"]),
                in_step1=sum(f["status"] == "in_step1" for f in v["calls"]),
                candidates=sum(f["status"] == "candidate" for f in v["calls"]),
                step1_main_sites=len([s for s in step1[k]["sites"] if s["side"] == "main"]),
                step1_sites_without_a_call=len(v["step1_sites_without_a_call"])) for k, v in sorted(prev.items(), key=lambda x: int(x[0]))]
with open(P("coverage", "bytecode_search_summary.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(allrows[0])); w.writeheader(); w.writerows(allrows)
