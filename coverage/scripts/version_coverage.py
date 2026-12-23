"""Coverage of the changed functionality, per case: PRE (old library), BREAKING (new library), FIXED (new library + fix).

Each variant runs the project's tests once in a fresh `--rm` container with the JaCoCo agent on the project's own
packages AND the updated library's packages. From each run the container returns:
  project.xml   JaCoCo report over the project's main classes
  library.xml   JaCoCo report over the library jar that variant resolves
  javap.txt     disassembly of that jar (used to find which library methods changed between versions)
Only JVMs that ran project classes count (coverage/tools/KeepTestJvms.java): Maven's own JVM is left out.
Test failures do not stop the build (-Dmaven.test.failure.ignore=true), so later modules run in every variant.
Each run is checked: PRE and FIXED must have no failing test, BREAKING must have one, and FIXED must run the number of
tests recorded in coverage/runs. A run that fails the check is kept with "problems" in run.json.
Output: coverage/version_runs/case<N>/<VARIANT>/{run.log.gz,project.xml.gz,library.xml.gz,javap.txt.gz,run.json}
Usage:  python -I coverage/scripts/version_coverage.py <root> --cases 13,20,70 | all [--force]
"""
import argparse, threading, base64, csv, datetime, gzip, io, json, os, re, shutil, subprocess, sys, tarfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_image

ap = argparse.ArgumentParser()
ap.add_argument("root"); ap.add_argument("--cases", required=True); ap.add_argument("--force", action="store_true"); ap.add_argument("--workers", type=int, default=2)
ap.add_argument("--variants", default="PRE,BREAKING,FIXED", help="comma-separated variants to run")
ap.add_argument("--output-dir", help="separate directory for diagnostic reruns; defaults to coverage/version_runs")
a = ap.parse_args()
variants = set(a.variants.split(","))
if not variants or not variants <= {"PRE", "BREAKING", "FIXED"}:
    ap.error("--variants must contain PRE, BREAKING or FIXED")
P = lambda *x: os.path.join(a.root, *x)
OUTPUT = a.output_dir or P("coverage", "version_runs")
cases = {c["case"]: c for c in json.load(open(P("fix_mining", "cases.json"), encoding="utf-8"))}
index = {int(r["case_number"]): r for r in csv.DictReader(open(P("fix_mining", "fixes_v1.0", "fix_index.csv"), encoding="utf-8"))}
CLI, SPLIT = P("coverage", "tools", "org.jacoco.cli-0.8.12-nodeps.jar"), P("coverage", "tools", "KeepTestJvms.java")
LIBRARY_PACKAGES = {"commons-io": "org.apache.commons.io.*", "xstream": "com.thoughtworks.xstream.*", "json": "org.json.*", "slf4j-api": "org.slf4j.*",
                    "mockito-core": "org.mockito.*", "h2": "org.h2.*", "dropwizard-sentry": "org.dhatim.dropwizard.*", "plexus-io": "org.codehaus.plexus.components.io.*",
                    "httpclient": "org.apache.http.*", "json-smart": "net.minidev.*", "jsoup": "org.jsoup.*"}
FIXED_VERSION = {14: "2.2.220", 114: "2.2.220", 53: "3.3.1", 163: "2.4.10", 168: "2.4.10"}   # fixes that move to another version
# btrplace: the failing tests (IssuesTest.testIssue100/101) are in the choco module. The harness command (-pl json -am)
# never runs them: found 2026-12-11. The modules after choco take hours, so they are left out.
ARGS = {163: "-pl choco -am", 168: "-pl choco -am"}
EXPECTED_TESTS = {163: 617, 168: 617}                                                       # as BREAKING in fix_index.csv
OLD_AGENT = {2: "0.8.2", 18: "0.8.2", 132: "0.8.2"}                                         # JMockit: see run_coverage.py
MIN_FREE_GB = 12


def docker(*x):
    return subprocess.run(["docker", *x], capture_output=True, text=True, encoding="utf-8", errors="replace")


def project_packages(c):
    out = subprocess.run(["git", "-C", P("fix_mining", "repos", c["repo"]), "ls-tree", "-r", "--name-only", c["id"]],
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    pk = {".".join(m.group(1).split("/")[:4]) for m in re.finditer(r"src/main/java/(.+)/[^/\n]+\.java$", out, re.M)}
    return sorted(p + ".*" for p in pk if not any(q != p and p.startswith(q + ".") for q in pk))


def script(includes, excludes, prefixes, jar, args, with_fix):
    fix = "git apply -v /tmp/v/fix.patch && echo FIX_APPLIED || { echo FIX_APPLY_FAILED; exit 3; }" if with_fix else ":"
    return f"""exec 2>&1
mkdir -p /tmp/v && tar -xf - -C /tmp/v
{fix}
sleep 1; touch /tmp/v/start; sleep 1
export JAVA_TOOL_OPTIONS="-javaagent:/tmp/v/agent.jar=destfile=/tmp/v/jacoco.exec,append=true,includes={includes}{',excludes=' + excludes if excludes else ''}"
mvn clean test -B {args} -Djacoco.skip=true -Dmaven.test.failure.ignore=true; echo MAVEN_EXIT=$?
unset JAVA_TOOL_OPTIONS
mkdir -p /tmp/v/split && javac -nowarn -cp /tmp/v/cli.jar -d /tmp/v/split /tmp/v/KeepTestJvms.java && java -cp /tmp/v/cli.jar:/tmp/v/split KeepTestJvms /tmp/v/jacoco.exec /tmp/v/tests.exec {prefixes} || {{ echo SPLIT_FAILED; exit 4; }}
CF=""; for d in $(find . -type d -path '*/target/classes'); do [ -n "$(find $d -newer /tmp/v/start | head -1)" ] && CF="$CF --classfiles $d" || echo "NOT_BUILT_IN_THIS_RUN $d"; done
java -jar /tmp/v/cli.jar report /tmp/v/tests.exec $CF --xml /tmp/v/project.xml
JAR=$(find / -name '{jar}' -path '*repository*' 2>/dev/null | head -1); echo "LIBRARY_JAR=$JAR"
if [ -n "$JAR" ]; then
  mkdir -p /tmp/v/lib && cd /tmp/v/lib && (unzip -qo "$JAR" || jar xf "$JAR"); rm -rf META-INF/versions
  echo LIBRARY_REPORT; java -jar /tmp/v/cli.jar report /tmp/v/tests.exec --classfiles /tmp/v/lib --xml /tmp/v/library.xml
  find . -name '*.class' ! -path './META-INF/*' | sort | xargs javap -c -p > /tmp/v/javap.txt
fi
for f in project.xml library.xml javap.txt; do echo "=== FILE $f"; gzip -c /tmp/v/$f | base64; echo "=== ENDFILE"; done
"""


LIST = os.path.join(OUTPUT, "images_to_remove.txt")      # kept on disk so that an interrupted batch still cleans up


LOCK = threading.Lock()
READY = {}                                           # image -> Event, set when the downloader has finished with it


def note(img):
    with LOCK: open(LIST, "a").write(img + "\n")


def remove(images):
    """Remove images we downloaded (those listed in LIST); keep the user's own."""
    with LOCK:
        ours = set(open(LIST).read().split()) if os.path.exists(LIST) else set()
        for img in images:
            if img in ours: docker("rmi", img)
        left = [i for i in dict.fromkeys(open(LIST).read().split()) if i not in images] if os.path.exists(LIST) else []
        if left: open(LIST, "w").write("\n".join(left) + "\n")
        elif os.path.exists(LIST): os.remove(LIST)


def clean():
    if os.path.exists(LIST):
        for img in dict.fromkeys(open(LIST).read().split()): docker("rmi", img)
        os.remove(LIST)
    fetch_image.clear()


def pull(img):
    if docker("images", "-q", img).stdout.strip(): return True
    note(img)
    for _ in range(3):
        try:
            if fetch_image.fetch(img): return True
        except Exception as exc:
            print(f"download of {img} failed: {exc!r}", flush=True)
    return False


def run(n, variant, tag, version):
    c = cases[n]
    d = os.path.join(OUTPUT, f"case{n}", variant); os.makedirs(d, exist_ok=True)
    done = os.path.join(d, "run.json")
    if os.path.exists(done) and not a.force: return
    img = f"ghcr.io/chains-project/breaking-updates:{c['id']}-{tag}"
    if img in READY: READY[img].wait()
    if not pull(img):
        print(f"case {n} {variant}: image pull failed", flush=True); return
    pk = project_packages(c)
    includes = ":".join(pk + [LIBRARY_PACKAGES[c["artifact"]]])
    prefixes = ":".join(p[:-1].replace(".", "/") for p in pk)
    agent = P("coverage", "tools", f"org.jacoco.agent-{OLD_AGENT.get(n, '0.8.12')}-runtime.jar")
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as t:
        t.add(agent, "agent.jar"); t.add(CLI, "cli.jar"); t.add(SPLIT, "KeepTestJvms.java")
        if variant == "FIXED":
            t.add(P("fix_mining", "fixes_v1.0", index[n]["patch"]), "fix.patch")
    start, name = datetime.datetime.now(), f"verscov-case{n}-{variant.lower()}"
    try:
        out = subprocess.run(["docker", "run", "--rm", "-i", "--name", name, "--entrypoint", "sh", img, "-c",
                              script(includes, "*Test*" if n in OLD_AGENT else "", prefixes, f"{c['artifact']}-{version}.jar", ARGS.get(n, ""), variant == "FIXED")],
                             input=buf.getvalue(), stdout=subprocess.PIPE, timeout=3600).stdout
    except subprocess.TimeoutExpired:
        docker("kill", name); print(f"case {n} {variant}: no result after 60 minutes", flush=True); return
    text = out.decode("utf-8", "replace")
    sizes = {}
    for f, b in re.findall(r"=== FILE (\S+)\n(.*?)=== ENDFILE", text, re.S):
        raw = base64.b64decode("".join(b.split()))
        data = gzip.decompress(raw) if raw else b""
        sizes[f] = len(data)
        open(os.path.join(d, f + ".gz"), "wb").write(gzip.compress(data, mtime=0))
    log = text.split("=== FILE ")[0]
    open(os.path.join(d, "run.log.gz"), "wb").write(gzip.compress(log.encode("utf-8"), mtime=0))
    totals = [tuple(map(int, x)) for x in re.findall(r"Tests run: (\d+), Failures: (\d+), Errors: (\d+), Skipped: \d+\s*$", log, re.M)]
    rec = dict(case=n, variant=variant, library=f"{c['group']}:{c['artifact']}:{version}", includes=includes, sizes=sizes,
               tests=sum(x[0] for x in totals), failures=sum(x[1] for x in totals), errors=sum(x[2] for x in totals),
               maven_exit=(re.findall(r"MAVEN_EXIT=(\d+)", log) or [""])[0], jar=(re.findall(r"LIBRARY_JAR=(.*)", log) or [""])[0].strip(),
               fix_applied="FIX_APPLIED" in log, sessions=re.findall(r"JVM_SESSION (.*)", log),
               library_mismatch=log.split("LIBRARY_REPORT")[-1].count("does not match") if "LIBRARY_REPORT" in log else None,
               seconds=round((datetime.datetime.now() - start).total_seconds()), date=datetime.date.today().isoformat())
    bad, want = rec["failures"] + rec["errors"], json.load(open(P("coverage", "runs", f"case{n}.json"), encoding="utf-8"))["build"]["tests"]
    want = EXPECTED_TESTS.get(n, want)
    problems = []
    if rec["maven_exit"] != "0": problems.append("maven exit " + rec["maven_exit"])
    if variant != "BREAKING" and bad: problems.append(f"{bad} failing tests")
    if variant == "BREAKING" and not bad: problems.append("no failing test")
    if variant == "FIXED" and rec["tests"] != want: problems.append(f"{rec['tests']} tests, expected {want}")
    if variant == "FIXED" and not rec["fix_applied"]: problems.append("fix not applied")
    if not any("KEPT" in s for s in rec["sessions"]): problems.append("no test JVM found")
    if rec["library_mismatch"]: problems.append(f"{rec['library_mismatch']} library classes do not match the jar")
    rec["problems"] = problems
    ok = all(sizes.get(f) for f in ("project.xml", "library.xml", "javap.txt"))
    if ok:                                           # incomplete runs are not marked done, so they are repeated
        json.dump(rec, open(done, "w", encoding="utf-8", newline="\n"), indent=1)
    print(f"case {n} {variant}: {'ok' if ok else 'INCOMPLETE'} {problems or ''} tests={rec['tests']} F={rec['failures']} E={rec['errors']} {os.path.basename(rec['jar'])} "
          f"mvn={rec['maven_exit']} {rec['sessions']} {rec['seconds']}s", flush=True)


os.makedirs(OUTPUT, exist_ok=True)
todo = list(cases) if a.cases == "all" else [int(x) for x in a.cases.split(",")]
VARIANTS = lambda n: tuple(x for x in (("PRE", "pre", cases[n]["old"]), ("BREAKING", "breaking", cases[n]["new"]), ("FIXED", "breaking", FIXED_VERSION.get(n, cases[n]["new"]))) if x[0] in variants)
is_done = lambda n: not a.force and all(os.path.exists(os.path.join(OUTPUT, f"case{n}", v, "run.json")) for v, _, _ in VARIANTS(n))
image = lambda n, tag: f"ghcr.io/chains-project/breaking-updates:{cases[n]['id']}-{tag}"
queue = [n for n in sorted(todo, key=lambda n: (cases[n]["repo"], n)) if not is_done(n)]   # same project together: shared layers
repos = list(dict.fromkeys(cases[n]["repo"] for n in queue))
left = {r: sum(cases[n]["repo"] == r for n in queue) for r in repos}
imgs = {r: list(dict.fromkeys(image(n, t) for n in queue if cases[n]["repo"] == r for _, t, _ in VARIANTS(n))) for r in repos}
for r in repos:
    for i in imgs[r]: READY[i] = threading.Event()
started = threading.Semaphore(2)                     # the downloader stays at most 2 projects ahead of the tests


def downloader():
    for r in repos:
        started.acquire()
        for i in imgs[r]:
            try:
                while shutil.disk_usage(a.root).free / 1e9 < MIN_FREE_GB: time.sleep(60)
                pull(i)
            except Exception as exc:
                print(f"download of {i} failed: {exc!r}", flush=True)
            READY[i].set()


def worker():
    while True:
        with LOCK:
            if not queue: return
            n = queue.pop(0)
        for variant, tag, version in VARIANTS(n):
            try:
                run(n, variant, tag, version)
            except Exception as exc:                 # one bad run must not stop the batch
                print(f"case {n} {variant}: script error {exc!r}", flush=True)
        r = cases[n]["repo"]
        with LOCK:
            left[r] -= 1; finished = left[r] == 0
        if finished:                                 # all cases of this project done: remove its images and cached layers
            remove(imgs[r]); fetch_image.forget(imgs[r], keep=[i for x in repos if left[x] for i in imgs[x]])
            started.release()


import time
threading.Thread(target=downloader, daemon=True).start()
workers = [threading.Thread(target=worker) for _ in range(a.workers)]
for w in workers: w.start()
for w in workers: w.join()
clean()
print("BATCH_DONE")
