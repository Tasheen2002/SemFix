"""Step 1 of the coverage deep check: find every place in the client code that can reach the changed behaviour.

For each of the 56 BEHAVIORAL cases, the project source at the BREAKING commit (fix_mining/repos, read-only, via
`git grep`) is searched with a pattern for the API whose behaviour changed. Each hit is an "affected site".
Each site is then marked:
  fixed_by_patch   the frozen fix (fixes_v1.0) changes that line (or a line within 3 lines of it)
  side             main (production code / config) or test
The pattern, the scope of the fix and the reason are defined per project-dependency group in GROUPS below, so the
judgement is written down once and can be reviewed.

Fix scope:
  global      the fix changes which library version / provider / setting the whole program uses; every site is
              affected by the fix at once (verified by a mechanism check in step 3, not by covering every site)
  module      a setting that applies to one Maven module only (Mockito MockMaker file): sites in other modules
              are NOT covered by the fix
  local       the fix edits specific lines; every unedited site can still show the new behaviour
  test_only   the fix edits only tests or expected outputs; main-code sites keep the new library behaviour,
              which is acceptable only if that new behaviour is intended (judged per case)

Output: coverage/affected_sites.json (all sites) and coverage/affected_sites_summary.csv (one row per case).
Usage:  python -I coverage/scripts/affected_sites.py <root>
"""
import csv, json, os, re, subprocess, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
P = lambda *x: os.path.join(ROOT, *x)

# key: "<slug>::<group>:<artifact>"
GROUPS = {
    # ---- SLF4J 2 ignores the 1.7-style binding and falls back to NOP (36 cases, 7 projects) -----------------------
    **{k: dict(scope="global", paths=["*.java"],
               pattern=r"LoggerFactory\.get(Logger|ILoggerFactory)\b|\(ch\.qos\.logback\.[\w.]*\)|\(\s*(Logger|LoggerContext)\s*\)\s*LoggerFactory|@Slf4j\b",
               why="Provider selection is decided once per JVM by slf4j-api; a fix that supplies an SLF4J-2 provider "
                   "changes every LoggerFactory call at once. Evidence = no NOP/no-provider fallback in the fixed run.")
       for k in ["retest/recheck::org.slf4j:slf4j-api", "feedzai/pdb::org.slf4j:slf4j-api",
                 "s4u/sign-maven-plugin::org.slf4j:slf4j-api", "alphagov/pay-adminusers::org.slf4j:slf4j-api",
                 "searls/jasmine-maven-plugin::org.slf4j:slf4j-api", "jadler-mocking/jadler::org.slf4j:slf4j-api",
                 "pac4j/dropwizard-pac4j::org.slf4j:slf4j-api"]},
    # ---- Mockito 5 default mock maker (5 cases) -------------------------------------------------------------------
    "pholser/junit-quickcheck::org.mockito:mockito-core": dict(
        scope="module", module_of_fix="core", paths=["*.java"], pattern=r"@Mock\b|@Spy\b|\bmock\(|\bspy\(",
        why="The MockMaker file restores the subclass mock maker only for the module whose test resources contain "
            "it (core). Mocks in other modules still use Mockito 5's inline default."),
    "googleapis/gax-java::org.mockito:mockito-core": dict(
        scope="module", module_of_fix="gax", paths=["*.java"], pattern=r"@Mock\b|@Spy\b|\bmock\(|\bspy\(",
        why="As above; the MockMaker file is in gax/src/test/resources only."),
    # ---- one-off mechanisms ------------------------------------------------------------------------------------
    "damianszczepanik/cucumber-reporting::commons-io:commons-io": dict(
        scope="local", paths=["*.java"], pattern=r"FileUtils\.\w+\(",
        why="commons-io 2.11 throws IllegalArgumentException (not IOException) for invalid copy arguments; every "
            "FileUtils call inside a catch(IOException) can now escape."),
    "geosolutions-it/geostore::com.h2database:h2": dict(
        scope="global", paths=["*.java", "*.sql", "*.xml"], flags=["-i"], pattern=r"varchar\s*\(\s*[0-9]{7,}|length\s*=\s*[0-9]{7,}",
        why="The fix moves to h2 2.2.220, which accepts the large VARCHAR again; every DDL/column definition is "
            "affected by the version, not by an edit."),
    "apache/logging-chainsaw::com.thoughtworks.xstream:xstream": dict(
        scope="test_only", paths=["*.java"], pattern=r"new XStream\(|\.fromXML\(|createObjectInputStream\(|allowTypes|addPermission",
        why="XStream 1.4.18+ rejects types that are not explicitly allowed. The developer fix adds allowTypes in the "
            "test only; main-code XStream readers are unchanged."),
    "alphagov/pay-cardid::org.dhatim:dropwizard-sentry": dict(
        scope="local", paths=["*.yaml", "*.yml", "*.java", "*.json"], pattern=r"stacktraceAppPackages",
        why="dropwizard-sentry rejects the removed `stacktraceAppPackages` property; every config file that sets it "
            "fails to load."),
    "codehaus-plexus/plexus-archiver::org.codehaus.plexus:plexus-io": dict(
        scope="global", paths=["src/main/*.java"], pattern=r"resource\.isDirectory\(\)|res\.isDirectory\(\)|\.isSymbolicLink\(\)",
        why="Fixed by a later plexus-io version (3.3.1) that restores isDirectory() for symlinks to directories."),
    "jericks/geoserver-shell::org.json:json": dict(
        scope="local", paths=["*.java"], pattern=r"\.getString\(",
        why="org.json 20230227 getString() throws for non-string values; every getString call on server JSON can "
            "throw if the value is not a string."),
    "lookfirst/sardine::org.apache.httpcomponents:httpclient": dict(
        scope="test_only", paths=["*.java"], pattern=r"super\.getMessage\(\)|catch \(HttpResponseException",
        why="httpclient prefixes status code and reason phrase in the exception message. The fix updates the test "
            "expectation; production messages now carry the new prefix (intended library behaviour)."),
    "btrplace/scheduler::net.minidev:json-smart": dict(
        scope="global", paths=["*.java"], pattern=r"new JSONParser\(|JSONValue\.parse\w*\(",
        why="Fixed by json-smart 2.4.10, which raises the nesting limit again; every parser call is affected by the "
            "version."),
    "SPARQL-Anything/sparql.anything::org.jsoup:jsoup": dict(
        scope="test_only", paths=["*.java"], pattern=r"\.html\(\)|\.outerHtml\(\)",
        why="jsoup changed whitespace in html()/outerHtml() output. The fix regenerates the expected test file; "
            "production output now follows the new format (intended library behaviour)."),
}


def git(repo, *args):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout


def patch_changes(patch_text):
    """{path: dict(old_removed=set(old line numbers), old_hunks=[(start,len)], new_added=set(new line numbers))}"""
    files, cur = {}, None
    old = new = 0
    for l in patch_text.splitlines():
        if l.startswith("diff --git "):
            cur = None
        elif l.startswith("+++ "):
            path = l[4:].strip()
            path = path[2:] if path.startswith("b/") else path
            cur = files.setdefault(path, dict(old_removed=set(), new_added=set(), old_hunks=[], new_hunks=[]))
        elif l.startswith("@@") and cur is not None:
            m = re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", l)
            old, new = int(m.group(1)), int(m.group(3))
            cur["old_hunks"].append((old, int(m.group(2) or 1)))
            cur["new_hunks"].append((new, int(m.group(4) or 1)))
        elif cur is not None and l and l[0] in " +-" and not l.startswith(("+++", "---")):
            if l[0] == " ":
                old += 1; new += 1
            elif l[0] == "-":
                cur["old_removed"].add(old); old += 1
            else:
                cur["new_added"].add(new); new += 1
    return files


def old_to_new(changes, path, line):
    """Map a BREAKING line number to the fixed file's line number (None if the line was removed)."""
    ch = changes.get(path)
    if not ch:
        return line
    if line in ch["old_removed"]:
        return None
    shift = 0
    for (os_, ol), (ns, nl) in zip(ch["old_hunks"], ch["new_hunks"]):
        if line >= os_ + ol:
            shift += nl - ol
    # lines inside a hunk that were kept: walk the hunk precisely
    return line + shift


def module_of(path):
    parts = path.split("/")
    return parts[0] if len(parts) > 1 and parts[0] not in ("src",) else "."


def main():
    cases = {c["case"]: c for c in json.load(open(P("fix_mining", "cases.json"), encoding="utf-8"))}
    index = {int(r["case_number"]): r for r in csv.DictReader(open(P("fix_mining", "fixes_v1.0", "fix_index.csv"), encoding="utf-8"))}
    out, rows = {}, []
    for n in sorted(cases):
        c = cases[n]
        key = f"{c['slug']}::{c['group']}:{c['artifact']}"
        g = GROUPS[key]
        repo = P("fix_mining", "repos", c["repo"])
        patch_rel = index[n]["patch"]
        patch_text = open(P("fix_mining", "fixes_v1.0", patch_rel), encoding="utf-8", errors="replace").read()
        changes = patch_changes(patch_text)
        hits = git(repo, "grep", "-n", *g.get("flags", []), "-E", g["pattern"], c["id"], "--", *g["paths"])
        sites = []
        for h in hits.splitlines():
            _, path, line, text = h.split(":", 3)
            line = int(line)
            side = "test" if "/src/test/" in "/" + path or path.startswith("src/test/") else "main"
            if "/target/" in "/" + path or text.strip().startswith(("//", "*", "/*")):
                continue                    # build output and commented-out code are not sites
            ch = changes.get(path)
            fixed = bool(ch) and any(abs(line - r) <= 3 for r in ch["old_removed"] | {o for o in ch["old_removed"]})
            sites.append(dict(path=path, line=line, new_line=old_to_new(changes, path, line), side=side,
                              module=module_of(path), text=text.strip()[:200], fixed_by_patch=fixed))
        main_sites = [s for s in sites if s["side"] == "main"]
        rec = dict(case=n, group=key, scope=g["scope"], why=g["why"], pattern=g["pattern"], patch=patch_rel,
                   fix_files=sorted(changes), fix_added_lines={p: sorted(v["new_added"]) for p, v in changes.items()},
                   module_of_fix=g.get("module_of_fix"), sites=sites)
        if g["scope"] == "module":
            rec["sites_outside_fixed_module"] = sum(1 for s in sites if s["module"] != g["module_of_fix"])
        out[n] = rec
        rows.append(dict(case=n, project=c["slug"], dependency=f"{c['group']}:{c['artifact']}", scope=g["scope"],
                         sites_total=len(sites), sites_main=len(main_sites),
                         sites_test=len(sites) - len(main_sites),
                         main_sites_fixed_by_patch=sum(s["fixed_by_patch"] for s in main_sites),
                         main_sites_not_fixed=sum(not s["fixed_by_patch"] for s in main_sites),
                         sites_outside_fixed_module=rec.get("sites_outside_fixed_module", ""),
                         fix_files=";".join(sorted(changes))))
    os.makedirs(P("coverage"), exist_ok=True)
    json.dump(out, open(P("coverage", "affected_sites.json"), "w", encoding="utf-8"), indent=1)
    with open(P("coverage", "affected_sites_summary.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} cases -> coverage/affected_sites.json, coverage/affected_sites_summary.csv")


if __name__ == "__main__":
    main()
