"""Hidden tests for the coverage deep check (coverage/hidden_tests/case<N>: Cases 13, 14, 20, 53, 70, 114, 163, 168, 181).

Each hidden test (coverage/hidden_tests/case<N>/..., written by the researchers, never shown to a repair tool) runs
three times, each in a fresh `--rm` container (workspace never mounted; pulled images removed afterwards):
  PRE       the BUMP PRE image (old library)                 + hidden test
  BREAKING  the BUMP BREAKING image (new library)            + hidden test
  FIXED     the BREAKING image + the frozen fix (fixes_v1.0) + hidden test
Reading the result:
  PRE pass, BREAKING fail, FIXED pass  -> the fix repairs this spot too
  PRE pass, BREAKING fail, FIXED fail  -> the breaking behaviour is still there after the fix (tests miss it)
  PRE pass, BREAKING pass, FIXED pass  -> the spot is not affected by the update (observable result unchanged)
Output: coverage/hidden_tests/results.json and coverage/hidden_tests/runs/case<N>_<variant>.log
Differential tests (they print HIDDEN_OUT lines and assert nothing) are judged by comparing BREAKING/FIXED output
with PRE output (differs_from_PRE).
Usage:  python -I coverage/scripts/run_hidden_tests.py <root> [--cases 13,20,70]
        python -I coverage/scripts/run_hidden_tests.py <root> --cases 20 --patch <file> --variant CORRECTED [--out f.json]
"""
import argparse, csv, io, json, os, re, subprocess, tarfile

ap = argparse.ArgumentParser()
ap.add_argument("root"); ap.add_argument("--cases", default="13,20,70")
ap.add_argument("--patch", help="run ONLY the BREAKING image + this patch (one case), e.g. a corrected fix or an LLM patch")
ap.add_argument("--variant", default="PATCHED", help="name of that run (with --patch)")
ap.add_argument("--out", help="with --patch: write this run's result to this JSON file instead of results.json")
a = ap.parse_args()
if a.patch and "," in a.cases:
    ap.error("--patch needs exactly one case")
ROOT = a.root
P = lambda *x: os.path.join(ROOT, *x)
cases = {c["case"]: c for c in json.load(open(P("fix_mining", "cases.json"), encoding="utf-8"))}
index = {int(r["case_number"]): r for r in csv.DictReader(open(P("fix_mining", "fixes_v1.0", "fix_index.csv"), encoding="utf-8"))}
run_dir = P("coverage", "hidden_tests", "runs"); os.makedirs(run_dir, exist_ok=True)


def docker(*x):
    return subprocess.run(["docker", *x], capture_output=True, text=True, encoding="utf-8", errors="replace")


def bundle(n, with_fix):
    root = P("coverage", "hidden_tests", f"case{n}")
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as t:
        for d, _, fs in os.walk(root):
            for f in fs:
                full = os.path.join(d, f)
                t.add(full, "tests/" + os.path.relpath(full, root).replace(os.sep, "/"))
        if with_fix:
            t.add(a.patch if a.patch else P("fix_mining", "fixes_v1.0", index[n]["patch"]), "fix.patch")
    return buf.getvalue()


def test_classes(n):
    root = P("coverage", "hidden_tests", f"case{n}")
    return [f[:-5] for _, _, fs in os.walk(root) for f in fs if f.endswith(".java")]


EXTRA = {163: " -pl json -am", 168: " -pl json -am"}      # as in the harness


def script(classes, with_fix, extra=""):
    fix = ("if git apply -v /tmp/h/fix.patch; then echo FIX_APPLIED; else echo FIX_APPLY_FAILED; exit 3; fi\n" if with_fix else "")
    return f"""exec 2>&1
mkdir -p /tmp/h && tar -xf - -C /tmp/h
{fix}cp -rv /tmp/h/tests/. .
mvn -B test -Dtest={','.join(classes)} -DfailIfNoTests=false -Dsurefire.failIfNoSpecifiedTests=false -Djacoco.skip=true{extra}; echo MAVEN_EXIT=$?
"""


def class_rows(text):
    """(run, failures, errors, skipped, class) per test class; old surefire names the class only on the Running line."""
    rows, current = [], None
    for l in text.splitlines():
        m = re.match(r"(?:\[INFO\] )?Running ([\w.$]+)\s*$", l)
        if m:
            current = m.group(1)
        m = re.search(r"Tests run: (\d+), Failures: (\d+), Errors: (\d+), Skipped: (\d+)(.*)", l)
        if m and "Time elapsed" in m.group(5):
            named = re.search(r" in ([\w.$]+)\s*$", m.group(5))
            name = named.group(1) if named else current
            if name:
                rows.append((*m.groups()[:4], name))
    return rows


def outcome(text, classes):
    rows = class_rows(text)
    mine = [r for r in rows if r[4].split(".")[-1] in classes]
    if not mine:
        return "DID_NOT_RUN"
    t, f, e = (sum(int(r[i]) for r in mine) for i in range(3))
    return "PASS" if t > 0 and f == e == 0 else "FAIL"


def per_class(text, classes):
    out = {}
    for r in class_rows(text):
        k = r[4].split(".")[-1]
        if k in classes:
            out[k] = "PASS" if int(r[0]) > 0 and r[1] == r[2] == "0" else "FAIL"
    return out


RES = P("coverage", "hidden_tests", "results.json")
results = json.load(open(RES, encoding="utf-8")) if os.path.exists(RES) else {}
RUNS = (("PRE", "pre", False), ("BREAKING", "breaking", False), ("FIXED", "breaking", True))
for n in [int(x) for x in a.cases.split(",")]:
    c, classes, res = cases[n], test_classes(n), {}
    runs = ((a.variant, "breaking", True),) if a.patch else RUNS
    had_before = {tag: bool(docker("images", "-q", f"ghcr.io/chains-project/breaking-updates:{c['id']}-{tag}").stdout.strip())
                  for tag in ("pre", "breaking")}         # checked once, before anything is pulled
    for i, (variant, tag, with_fix) in enumerate(runs):
        img = f"ghcr.io/chains-project/breaking-updates:{c['id']}-{tag}"
        if not docker("images", "-q", img).stdout.strip():
            docker("pull", "-q", img)
        log = os.path.join(run_dir, f"case{n}_{variant}.log")
        with open(log, "wb") as out:
            subprocess.run(["docker", "run", "--rm", "-i", "--name", f"hidden-case{n}-{variant.lower()}", "--entrypoint", "sh", img, "-c",
                            script(classes, with_fix, EXTRA.get(n, ""))], input=bundle(n, with_fix), stdout=out, stderr=subprocess.STDOUT)
        text = open(log, encoding="utf-8", errors="replace").read()
        first_error = next((l.strip() for l in text.splitlines() if re.search(r"(Exception|Error|expected)[:<]", l) and "at " not in l[:8]), "")
        res[variant] = dict(result="FIX_APPLY_FAILED" if "FIX_APPLY_FAILED" in text else outcome(text, classes),
                            per_class=per_class(text, classes), first_error=first_error[:300], log=os.path.relpath(log, ROOT))
        obs = re.findall(r"^HIDDEN_OUT\|(\d+)\|(.*)\|\s*$", text, re.M)       # differential tests print, not assert
        if obs:
            res[variant]["observations"] = {i: v for i, v in obs}
        print(f"case {n} {variant}: {res[variant]['result']} {res[variant]['per_class']}  {first_error[:120]}", flush=True)
        later_same_image = any(t == tag for _, t, _ in runs[i + 1:])
        if not had_before[tag] and not later_same_image:      # remove pulled images once no later run needs them
            docker("rmi", img)
    if "observations" in res.get("PRE", {}):
        pre = res["PRE"]["observations"]
        for v in ("BREAKING", "FIXED"):
            o = res[v].get("observations", {})
            res[v]["differs_from_PRE"] = sorted((i for i in set(pre) | set(o) if o.get(i) != pre.get(i)), key=int)
            print(f"case {n} {v}: {len(res[v]['differs_from_PRE'])} of {len(pre)} outputs differ from PRE", flush=True)
    if a.patch and a.out:
        json.dump(dict(case=n, tests=classes, patch=a.patch, **res), open(a.out, "w", encoding="utf-8"), indent=1)
        continue
    entry = results.get(str(n), {}) if a.patch else {}
    entry.update(dict(case=n, tests=classes, **res))
    results[str(n)] = entry
json.dump(results, open(RES, "w", encoding="utf-8"), indent=1)
