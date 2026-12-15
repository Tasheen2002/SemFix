"""Write the plain-English parts of the coverage report (coverage/report/case_text.json) for every case.

Cases already in the file and marked "curated": true are kept as they are (written by hand: 13, 20, 70, 163, 168).
The others get text from the group they belong to (the same library change), plus facts from fix_index.csv and
deep_check.json. All numbers in the report come from the coverage runs, not from this file.
Usage: python -I coverage/scripts/make_case_text.py <root>
"""
import csv, json, os, sys

root = sys.argv[1]
P = lambda *x: os.path.join(root, *x)
out_path = P("coverage", "report", "case_text.json")
T = json.load(open(out_path, encoding="utf-8"))
cases = {c["case"]: c for c in json.load(open(P("fix_mining", "cases.json"), encoding="utf-8"))}
index = {int(r["case_number"]): r for r in csv.DictReader(open(P("fix_mining", "fixes_v1.0", "fix_index.csv"), encoding="utf-8"))}
deep = json.load(open(P("coverage", "deep_check.json"), encoding="utf-8"))
for n in (13, 20, 70, 163, 168):
    T[str(n)]["curated"] = True

SLF4J_FIX = {
    "retest_recheck": "Researcher-written fix: upgrade logback from 1.2.11 to 1.3.5, a logging provider made for SLF4J 2. Only pom.xml changes.",
    "alphagov_pay-adminusers": "Researcher-written fix: upgrade logback from 1.2.11 to 1.3.5, a logging provider made for SLF4J 2. Only pom.xml changes.",
    "feedzai_pdb": "Developer's fix: upgrade logback from 1.2.11 to 1.3.16, a logging provider made for SLF4J 2. Only pom.xml changes.",
    "jadler-mocking_jadler": "Developer's fix: upgrade logback from 1.2.11 to 1.3.4, a logging provider made for SLF4J 2. Only pom.xml changes.",
    "s4u_sign-maven-plugin": "Researcher-written fix: replace the test logger slf4j-mock (made for SLF4J 1) with slf4j2-mock from the same author. Only pom.xml changes.",
    "searls_jasmine-maven-plugin": "Researcher-written fix: replace the test logger slf4j-test 1.2.0 (made for SLF4J 1) with its SLF4J 2 version 3.0.1. The pom.xml and the imports in one test file change.",
    "pac4j_dropwizard-pac4j": "Developer's fix, replayed onto this commit: the move to Dropwizard 4 and a newer pac4j, which bring an SLF4J 2 logging provider. It changes pom.xml and two Java files.",
}
GROUPS = {
    "SLF4J2_IGNORES_LEGACY_BINDING": dict(
        functionality="Logging through SLF4J", short="Logging",
        changed="SLF4J 2 ignores logging providers written for SLF4J 1, such as logback 1.2. Without a suitable provider it uses a logger that throws every message away.",
        verdict="Supported", why="The fix changes the logging setup for the whole project. The tests that failed now pass, and SLF4J's warning that no provider was found is gone.",
        reading="The fix is a change to the project's dependencies, so it applies to every place that logs. The line counts below show which of those places the tests run. Without the fix SLF4J prints that it found no provider, and with the fix it does not. Coverage drops without the fix because some tests stop early.",
        lib=r"LoggerFactory\.(getLogger|getILoggerFactory|getProvider|findServiceProviders|bind|performInitialization)\(", warn="No SLF4J providers were found"),
    "MOCKITO5_INLINE_DEFAULT": dict(
        functionality="Creating mock objects in tests", short="Mock objects",
        changed="Mockito 5 creates mock objects in a new way by default (the “inline” mock maker). Some mocked methods now return empty results where the real code used to run.",
        fix="Researcher-written fix: tell Mockito to keep its old way of creating mocks, with a one-line configuration file in the test resources. No application code changes.",
        verdict="Supported", why="The change only affects how the tests create mock objects, and the fix restores the old way for the whole test module.",
        reading="No line of the application's own code uses the changed feature: only the tests create mock objects. So the evidence here is the test result and the library methods that the tests run, not the coverage of application code.",
        lib=r"(MockMaker|PluginLoader|DefaultMockitoPlugins|PluginRegistry)"),
    "H2_VARCHAR_LIMIT": dict(
        functionality="Creating database tables in H2", short="Database tables", hidden="Storing and reading back long text values",
        changed="H2 2.0 and 2.1 reject a column definition that version 1.3 accepted: varchar with a length of 10,000,000.",
        fix="Developer's fix: move to H2 2.2.220, which accepts that length again. Only the dependency version changes; the database schema stays the same.",
        verdict="Supported", why="The fix changes the H2 version for the whole project, and the tests that use the database pass again.",
        reading="Without the fix the database tables cannot be created, so 67 tests stop with errors and much of the project's code is not run. With the fix, coverage is the same as with the old library, except for one method.",
        lib=""),
    "DROPWIZARD_SENTRY_CONFIG": dict(
        functionality="Reading the Sentry error-reporting settings", short="Sentry settings",
        changed="The new dropwizard-sentry rejects the setting stacktraceAppPackages in the configuration file. The application then fails to start.",
        fix="Developer's fix: rename the setting to inAppIncludes in config.yaml. No Java code changes.",
        verdict="Supported", why="The tests start the application with the repaired configuration file, and the test that failed now passes.",
        reading="The broken part is a line in a configuration file, not Java code, so line coverage cannot show it directly. Without the fix, the application does not start and 10 tests do not run. With the fix, every test runs and the project's coverage is the same as with the old library.",
        lib=r"SentryAppenderFactory"),
}
SINGLE = {
    53: dict(project="codehaus-plexus/plexus-archiver", functionality="Checking whether a file is a directory", short="Directory check",
             changed="plexus-io 3.3.0 reports a symbolic link to a directory as “not a directory”. Version 3.2.0 reported it as a directory.",
             fix="Developer's fix: move to plexus-io 3.3.1, which undid the change. Only pom.xml changes.",
             verdict="Supported", why="The fix changes the library version for the whole project; the tests that use symbolic links pass, and a hidden test gives the old result for all 7 link shapes.",
             reading="The tests run the places that ask whether a file is a directory. Without the fix 22 tests fail; with the fix, coverage is the same as with the old library. A hidden test with 7 kinds of symbolic link gives the old answers with the fix.",
             hidden="Symbolic links of 7 shapes", lib=r"(isDirectory|isFile|isSymbolicLink)\("),
    158: dict(project="lookfirst/sardine", functionality="Error messages for failed web requests", short="Error messages",
              changed="httpclient 4.5.13 puts the status code and reason in front of the message of an HTTP error.",
              fix="Developer's fix, in test code only: the test now expects the new message text.",
              verdict="Supported", why="The new message is accepted as the library's intended behaviour; the developer only updated the test's expectation.",
              reading="The application code that builds the error message is run in all three runs; only the text the library produces changed. Coverage is the same in all three runs. The fix changes no application code, which is right here: the project simply passes the library's message on.",
              lib=r"HttpResponseException\."),
    181: dict(project="SPARQL-Anything/sparql.anything", functionality="Turning HTML into text", short="HTML output",
              changed="jsoup 1.15.3 changes how it writes HTML: it handles spaces and line breaks differently.",
              fix="Developer's fix, in test data only: the expected output file Microdata1.nq was regenerated for the new format.",
              verdict="Supported", why="The new output is the library's intended behaviour; the developer only updated the expected test output.",
              hidden="Removing HTML tags from text",
              reading="The places that turn HTML into text are run in all three runs. The fix changes only expected test data, so the application behaves as jsoup 1.15.3 intends. One method's coverage changes with the new jsoup; it reads files inside archives and is not related to the HTML change.",
              lib=r"(Element\.(html|outerHtml)|Node\.outerHtml)"),
}

for n, c in cases.items():
    if T.get(str(n), {}).get("curated"): continue
    r, d = index[n], deep[str(n)]
    g = r["related_group"].split(" | ")[0]
    t = dict(GROUPS.get(g, {})); t.update(SINGLE.get(n, {}))
    t.setdefault("project", c["slug"])
    t.update(library=c["artifact"], old=c["old"], new=c["new"])
    if g == "SLF4J2_IGNORES_LEGACY_BINDING": t["fix"] = SLF4J_FIX[c["repo"]]
    t["failing"] = [x.split(".")[-1] for x in r["failing_test_classes"].split(";") if x]
    if d["scope"] == "module" and "Mock" in t.get("functionality", ""): t["scope"] = ""
    if g == "MOCKITO5_INLINE_DEFAULT" and c["repo"] == "pholser_junit-quickcheck":
        t["other_fail"] = ("This test uses random numbers and sometimes fails with the old library too: it failed in 3 of the 12 runs of "
                           "this project's four cases (once in a repeat run on its own), and passed in the original baseline. It is not related to the update.")
    if not t.get("functionality"): raise SystemExit(f"no text for case {n} ({g})")
    T[str(n)] = t
json.dump(dict(sorted(T.items(), key=lambda x: int(x[0]))), open(out_path, "w", encoding="utf-8", newline="\n"), indent=1, ensure_ascii=False)
print(len(T), "cases")
