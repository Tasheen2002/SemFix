"""Coverage of the changed functionality, per case: PRE (old library), BREAKING (new library), FIXED (new library + fix).

Each variant runs the project's tests once in a fresh `--rm` container with the JaCoCo agent on the project's own
packages AND the updated library's packages. From each run the container returns:
  project.xml   JaCoCo report over the project's main classes
  library.xml   JaCoCo report over the library jar that variant resolves
  javap.txt     disassembly of that jar (used to find which library methods changed between versions)
Test failures do not stop the build (-Dmaven.test.failure.ignore=true), so later modules run in every variant.
Output: coverage/version_runs/case<N>/<VARIANT>/{run.log,project.xml,library.xml,javap.txt.gz,run.json}
Usage:  python -I coverage/scripts/version_coverage.py <root> --cases 13,20,70 [--force]
"""
import argparse, base64, csv, datetime, gzip, io, json, os, re, subprocess, tarfile

ap = argparse.ArgumentParser()
ap.add_argument("root"); ap.add_argument("--cases", required=True); ap.add_argument("--force", action="store_true")
a = ap.parse_args()
P = lambda *x: os.path.join(a.root, *x)
cases = {c["case"]: c for c in json.load(open(P("fix_mining", "cases.json"), encoding="utf-8"))}
index = {int(r["case_number"]): r for r in csv.DictReader(open(P("fix_mining", "fixes_v1.0", "fix_index.csv"), encoding="utf-8"))}
AGENT = P("coverage", "tools", "org.jacoco.agent-0.8.12-runtime.jar")
CLI = P("coverage", "tools", "org.jacoco.cli-0.8.12-nodeps.jar")
LIBRARY_PACKAGES = {"commons-io": "org.apache.commons.io.*", "xstream": "com.thoughtworks.xstream.*", "json": "org.json.*"}


def docker(*x):
    return subprocess.run(["docker", *x], capture_output=True, text=True, encoding="utf-8", errors="replace")


def project_packages(c):
    out = subprocess.run(["git", "-C", P("fix_mining", "repos", c["repo"]), "ls-tree", "-r", "--name-only", c["id"]],
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    pk = {".".join(m.group(1).split("/")[:4]) for m in re.finditer(r"src/main/java/(.+)/[^/\n]+\.java$", out, re.M)}
    return sorted(p + ".*" for p in pk if not any(q != p and p.startswith(q + ".") for q in pk))


def script(includes, jar, with_fix):
    fix = "git apply -v /tmp/v/fix.patch && echo FIX_APPLIED || { echo FIX_APPLY_FAILED; exit 3; }" if with_fix else ":"
    return f"""exec 2>&1
mkdir -p /tmp/v && tar -xf - -C /tmp/v
{fix}
export JAVA_TOOL_OPTIONS="-javaagent:/tmp/v/agent.jar=destfile=/tmp/v/jacoco.exec,append=true,includes={includes}"
mvn clean test -B -Djacoco.skip=true -Dmaven.test.failure.ignore=true; echo MAVEN_EXIT=$?
unset JAVA_TOOL_OPTIONS
CF=""; for d in $(find . -type d -path '*/target/classes'); do CF="$CF --classfiles $d"; done
java -jar /tmp/v/cli.jar report /tmp/v/jacoco.exec $CF --xml /tmp/v/project.xml
JAR=$(find / -name '{jar}' -path '*repository*' 2>/dev/null | head -1); echo "LIBRARY_JAR=$JAR"
if [ -n "$JAR" ]; then
  java -jar /tmp/v/cli.jar report /tmp/v/jacoco.exec --classfiles "$JAR" --xml /tmp/v/library.xml
  mkdir -p /tmp/v/lib && cd /tmp/v/lib && (unzip -qo "$JAR" || jar xf "$JAR") && find . -name '*.class' ! -path './META-INF/*' | sort | xargs javap -c -p > /tmp/v/javap.txt
fi
for f in project.xml library.xml javap.txt; do echo "=== FILE $f"; gzip -c /tmp/v/$f | base64; echo "=== ENDFILE"; done
"""


pulled = []
for n in [int(x) for x in a.cases.split(",")]:
    c = cases[n]
    includes = ":".join(project_packages(c) + [LIBRARY_PACKAGES[c["artifact"]]])
    for variant, tag, version in (("PRE", "pre", c["old"]), ("BREAKING", "breaking", c["new"]), ("FIXED", "breaking", c["new"])):
        d = P("coverage", "version_runs", f"case{n}", variant); os.makedirs(d, exist_ok=True)
        done = os.path.join(d, "run.json")
        if os.path.exists(done) and not a.force:
            print(f"case {n} {variant}: done, skipping"); continue
        img = f"ghcr.io/chains-project/breaking-updates:{c['id']}-{tag}"
        if not docker("images", "-q", img).stdout.strip():
            pulled.append(img)                  # removed at the very end: images share large layers
            for _ in range(5):                   # a pull can stall (seen 2026-12-11): give up after 30 minutes and retry
                try:
                    if subprocess.run(["docker", "pull", "-q", img], capture_output=True, timeout=1800).returncode == 0:
                        break
                except subprocess.TimeoutExpired:
                    print(f"pull of {img} stalled, retrying", flush=True)
            else:
                print(f"case {n} {variant}: image pull failed"); continue
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w") as t:
            t.add(AGENT, "agent.jar"); t.add(CLI, "cli.jar")
            if variant == "FIXED":
                t.add(P("fix_mining", "fixes_v1.0", index[n]["patch"]), "fix.patch")
        start = datetime.datetime.now()
        r = subprocess.run(["docker", "run", "--rm", "-i", "--entrypoint", "sh", img, "-c",
                            script(includes, f"{c['artifact']}-{version}.jar", variant == "FIXED")], input=buf.getvalue(), stdout=subprocess.PIPE)
        text = r.stdout.decode("utf-8", "replace")
        sizes = {}
        for f, b in re.findall(r"=== FILE (\S+)\n(.*?)=== ENDFILE", text, re.S):
            raw = base64.b64decode("".join(b.split()))
            data = gzip.decompress(raw) if raw else b""
            sizes[f] = len(data)
            if f == "javap.txt":
                open(os.path.join(d, "javap.txt.gz"), "wb").write(gzip.compress(data, mtime=0))
            else:
                open(os.path.join(d, f), "wb").write(data)
        log = text.split("=== FILE ")[0]
        open(os.path.join(d, "run.log"), "w", encoding="utf-8").write(log)
        totals = [tuple(map(int, x)) for x in re.findall(r"Tests run: (\d+), Failures: (\d+), Errors: (\d+), Skipped: \d+\s*$", log, re.M)]
        rec = dict(case=n, variant=variant, library=f"{c['group']}:{c['artifact']}:{version}", includes=includes, sizes=sizes,
                   tests=sum(x[0] for x in totals), failures=sum(x[1] for x in totals), errors=sum(x[2] for x in totals),
                   maven_exit=(re.findall(r"MAVEN_EXIT=(\d+)", log) or [""])[0], jar=(re.findall(r"LIBRARY_JAR=(.*)", log) or [""])[0],
                   fix_applied="FIX_APPLIED" in log, seconds=round((datetime.datetime.now() - start).total_seconds()), date=datetime.date.today().isoformat())
        ok = all(sizes.get(f) for f in ("project.xml", "library.xml", "javap.txt"))
        if ok:                                   # incomplete runs are not marked done, so they are repeated
            json.dump(rec, open(done, "w", encoding="utf-8"), indent=1)
        print(f"case {n} {variant}: {'ok' if ok else 'INCOMPLETE'} tests={rec['tests']} F={rec['failures']} E={rec['errors']} {rec['jar']} {sizes} {rec['seconds']}s", flush=True)
for img in pulled:
    docker("rmi", img)
