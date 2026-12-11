"""Step 2 of the coverage deep check: run each case's frozen fix with JaCoCo line coverage.

For case N, exactly like the harness (harness/scripts/evaluate_patch.py):
  * a fresh `--rm` container of the original BUMP BREAKING image; the workspace is never mounted
  * the frozen fix (fixes_v1.0) is applied with git apply
  * the case's own test command runs (mvn clean test -B; btrplace: -pl json -am)
Added for coverage:
  * the JaCoCo 0.8.12 agent (coverage/tools, SHA-1 checked against Maven Central) is attached to every JVM through
    JAVA_TOOL_OPTIONS, limited to the project's own packages (includes=...), so the POM's surefire argLine does not
    matter. Only the project's classes are measured.
  * after the tests, jacococli writes one XML report for all modules' target/classes; it is returned in the log
    (gzip + base64 between markers), so nothing has to be copied out of the container.
The coverage run is NOT a verdict: the harness verdicts stay authoritative. Its test results are compared with
frozen_fixes_v2 so that a run disturbed by the agent is noticed (agent output on stderr can break a test).

Images: a BREAKING image that was not present before the run is removed afterwards (our Docker rule).
Output: coverage/runs/case<N>.log, coverage/runs/case<N>.jacoco.xml, coverage/runs/case<N>.json
Usage:  python -I coverage/scripts/run_coverage.py <root> --cases 13,70 | all  [--keep-image] [--force]
"""
import argparse, base64, csv, datetime, gzip, io, json, os, re, subprocess, sys, tarfile

ap = argparse.ArgumentParser()
ap.add_argument("root"); ap.add_argument("--cases", required=True)
ap.add_argument("--keep-image", action="store_true"); ap.add_argument("--force", action="store_true")
a = ap.parse_args()
ROOT = a.root
P = lambda *x: os.path.join(ROOT, *x)
JACOCO = "0.8.12"
AGENT, CLI = P("coverage", "tools", f"org.jacoco.agent-{JACOCO}-runtime.jar"), P("coverage", "tools", f"org.jacoco.cli-{JACOCO}-nodeps.jar")
COMMAND = {163: "mvn clean test -B -pl json -am", 168: "mvn clean test -B -pl json -am"}   # as in the harness
# pdb (Cases 2, 18, 132): JMockit's bytecode reader cannot parse the dynamic constant that JaCoCo >= 0.8.3 adds to Java
# 11+ classes (28 test errors in v1). Excluding the test classes alone did not help (the mocked main classes are read
# too), so these cases use the JaCoCo 0.8.2 agent, which predates that constant. The report tool stays 0.8.12.
OLD_AGENT = {2: "0.8.2", 18: "0.8.2", 132: "0.8.2"}
TEST_CLASSES = "*Test*"      # no "$" here: the value passes through a shell, which would expand it
EXCLUDES = {2: TEST_CLASSES, 18: TEST_CLASSES, 132: TEST_CLASSES}

cases = {c["case"]: c for c in json.load(open(P("fix_mining", "cases.json"), encoding="utf-8"))}
index = {int(r["case_number"]): r for r in csv.DictReader(open(P("fix_mining", "fixes_v1.0", "fix_index.csv"), encoding="utf-8"))}
todo = sorted(cases) if a.cases == "all" else [int(x) for x in a.cases.split(",")]
out_dir = P("coverage", "runs"); os.makedirs(out_dir, exist_ok=True)


def docker(*x):
    return subprocess.run(["docker", *x], capture_output=True, text=True, encoding="utf-8", errors="replace")


def project_packages(c):
    """Top-level packages of the project's main code (up to 4 segments), for the agent's includes filter."""
    r = subprocess.run(["git", "-C", P("fix_mining", "repos", c["repo"]), "ls-tree", "-r", "--name-only", c["id"]],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    pk = set()
    for f in r.stdout.splitlines():
        m = re.search(r"src/main/java/(.+)/[^/]+\.java$", f)
        if m:
            parts = m.group(1).split("/")
            pk.add(".".join(parts[:4]))            # 4 segments: org.codehaus.plexus.archiver, not all of plexus
    # drop packages already covered by a shorter prefix
    return sorted(p for p in pk if not any(q != p and p.startswith(q + ".") for q in pk))


def bundle(patch_path, agent=AGENT):
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as t:
        t.add(patch_path, "fix.patch"); t.add(agent, "agent.jar"); t.add(CLI, "cli.jar")
    return buf.getvalue()


def script(cmd, includes, excludes=""):
    return f"""exec 2>&1
mkdir -p /tmp/cov && tar -xf - -C /tmp/cov
echo '=== GIT APPLY ==='
if git apply -v /tmp/cov/fix.patch; then echo APPLY_OK; else echo APPLY_FAILED; exit 3; fi
echo '=== BUILD WITH COVERAGE ==='
export JAVA_TOOL_OPTIONS="-javaagent:/tmp/cov/agent.jar=destfile=/tmp/cov/jacoco.exec,append=true,includes={includes}{",excludes=" + excludes if excludes else ""}"
{cmd}; echo MAVEN_EXIT=$?
unset JAVA_TOOL_OPTIONS
echo '=== REPORT ==='
ls -la /tmp/cov/jacoco.exec 2>&1
ARGS=""
for d in $(find . -type d -path '*/target/classes' -not -path '*/test-classes*'); do
  ARGS="$ARGS --classfiles $d"
  s=$(dirname $(dirname $d))/src/main/java; [ -d "$s" ] && ARGS="$ARGS --sourcefiles $s"
done
echo "CLASSFILE_DIRS: $(echo $ARGS | grep -o 'classfiles' | wc -l)"
java -jar /tmp/cov/cli.jar report /tmp/cov/jacoco.exec $ARGS --xml /tmp/cov/report.xml; echo REPORT_EXIT=$?
echo '=== JACOCO_XML_GZ_B64 ==='
gzip -c /tmp/cov/report.xml | base64
echo '=== END_JACOCO ==='
"""


def summary_from_log(text):
    tests = [tuple(map(int, m.groups())) for m in re.finditer(r"Tests run: (\d+), Failures: (\d+), Errors: (\d+), Skipped: (\d+)\s*$", text, re.M)]
    status = (re.findall(r"BUILD (SUCCESS|FAILURE)", text) or ["NONE"])[0]
    mex = (re.findall(r"MAVEN_EXIT=(\d+)", text) or [""])[0]
    return dict(status=status, maven_exit=mex, aggregate_lines=len(tests),
                tests=sum(t[0] for t in tests), failures=sum(t[1] for t in tests), errors=sum(t[2] for t in tests))


for n in todo:
    c = cases[n]
    res_path = os.path.join(out_dir, f"case{n}.json")
    if os.path.exists(res_path) and not a.force:
        prev = json.load(open(res_path, encoding="utf-8"))
        if prev.get("xml"):
            print(f"case {n}: done, skipping"); continue
    img = f"ghcr.io/chains-project/breaking-updates:{c['id']}-breaking"
    had = bool(docker("images", "-q", img).stdout.strip())
    if not had:
        pull = docker("pull", "-q", img)
        if pull.returncode != 0:
            json.dump(dict(case=n, error="image pull failed", detail=pull.stdout[-500:] + pull.stderr[-500:]), open(res_path, "w"), indent=1)
            print(f"case {n}: image pull failed"); continue
    pkgs = project_packages(c)
    includes = ":".join(p + ".*" for p in pkgs) or "*"
    # -Djacoco.skip=true: some projects attach their own JaCoCo agent; two agents in one JVM crash it (Case 13)
    cmd = COMMAND.get(n, "mvn clean test -B") + " -Djacoco.skip=true"
    patch = P("fix_mining", "fixes_v1.0", index[n]["patch"])
    log_path = os.path.join(out_dir, f"case{n}.log")
    start = datetime.datetime.now()
    with open(log_path, "wb") as lout:
        subprocess.run(["docker", "run", "--rm", "-i", "--name", f"coverage-case{n}", "--entrypoint", "sh", img, "-c", script(cmd, includes, EXCLUDES.get(n, ""))],
                       input=bundle(patch, P("coverage", "tools", f"org.jacoco.agent-{OLD_AGENT[n]}-runtime.jar") if n in OLD_AGENT else AGENT), stdout=lout, stderr=subprocess.STDOUT)
    secs = round((datetime.datetime.now() - start).total_seconds())
    if not had and not a.keep_image:
        docker("rmi", img)
    text = open(log_path, encoding="utf-8", errors="replace").read()
    xml_path = None
    m = re.search(r"=== JACOCO_XML_GZ_B64 ===\s*\n(.*?)\n=== END_JACOCO ===", text, re.S)
    if m and m.group(1).strip():
        try:
            xml = gzip.decompress(base64.b64decode("".join(m.group(1).split())))
            xml_path = os.path.join(out_dir, f"case{n}.jacoco.xml")
            open(xml_path, "wb").write(xml)
        except Exception as exc:
            print(f"case {n}: could not decode the report: {exc}")
    # keep the log readable: drop the base64 block once decoded
    if xml_path:
        open(log_path, "w", encoding="utf-8").write(text[:m.start(1)] + "(decoded to " + os.path.basename(xml_path) + ")\n" + text[m.end(1):])
    rec = dict(case=n, date=datetime.date.today().isoformat(), jacoco=JACOCO, agent=OLD_AGENT.get(n, JACOCO), image=img, command=cmd, includes=includes, excludes=EXCLUDES.get(n, ""),
               patch=index[n]["patch"], seconds=secs, applied="APPLY_OK" in text, build=summary_from_log(text),
               xml=os.path.relpath(xml_path, ROOT) if xml_path else None)
    json.dump(rec, open(res_path, "w", encoding="utf-8"), indent=1)
    print(f"case {n}: {rec['build']['status']} exit={rec['build']['maven_exit']} tests={rec['build']['tests']} "
          f"F={rec['build']['failures']} E={rec['build']['errors']} xml={'yes' if xml_path else 'NO'} ({secs}s)", flush=True)
