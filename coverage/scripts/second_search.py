"""Second, independent search for affected sites (a check on step 1, coverage/scripts/affected_sites.py).

Step 1 searched for the specific API whose behaviour changed (a pattern written per group). A pattern can miss sites
(it did twice: Lombok @Slf4j, and case-sensitive SQL). This search does not use those patterns. It finds every
MAIN-code line that refers to the updated library at all: imports of its Java package, fully qualified names, and
every use of a class imported from it. Each such line is compared with the step-1 sites (same file, within 3 lines):

  in_step1     step 1 already has a site here
  candidate    the library is used here but step 1 has no site: read and judge (coverage/second_search_review.json)

For config-only mechanisms (dropwizard-sentry), the search is over every config file for the `sentry` section.
Output: coverage/second_search.json, coverage/second_search_summary.csv
Usage:  python -I coverage/scripts/second_search.py <root>
"""
import csv, json, os, re, subprocess, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
P = lambda *x: os.path.join(ROOT, *x)

# Java packages of each updated library (by artifact); config searches for config-only mechanisms
PACKAGES = {
    "slf4j-api": ["org.slf4j", "lombok.extern.slf4j"],
    "mockito-core": ["org.mockito"],
    "commons-io": ["org.apache.commons.io"],
    "h2": ["org.h2"],
    "xstream": ["com.thoughtworks.xstream"],
    "plexus-io": ["org.codehaus.plexus.components.io"],
    "json": ["org.json"],
    "httpclient": ["org.apache.http"],
    "json-smart": ["net.minidev"],
    "jsoup": ["org.jsoup"],
}
CONFIG = {"dropwizard-sentry": (r"sentry|stacktrace|inAppIncludes", ["*.yaml", "*.yml", "*.json", "*.properties"])}


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace").stdout


def is_main(path):
    p = "/" + path
    return "/src/test/" not in p and "/target/" not in p and "/test/" not in p


def is_comment(text):
    return text.strip().startswith(("//", "*", "/*"))


def library_lines(repo, commit, pkgs):
    """{path: [(line, text, kind)]} for main-code Java lines that refer to the library."""
    pkg_re = "|".join(re.escape(p) for p in pkgs)
    files = [f for f in git(repo, "grep", "-l", "-E", rf"\b({pkg_re})\.", commit, "--", "*.java").splitlines()]
    out = {}
    for f in files:
        path = f.split(":", 1)[1]
        if not is_main(path):
            continue
        src = git(repo, "show", f"{commit}:{path}").splitlines()
        classes = set()
        for l in src:
            m = re.match(rf"\s*import\s+(?:static\s+)?({pkg_re})\.([\w.]+?)(?:\.\*)?\s*;", l)
            if m:
                last = m.group(2).split(".")[-1]
                if last[:1].isupper():
                    classes.add(last)
                if "." in m.group(2):            # static import or nested class: the class is the last capitalised part
                    classes.update(x for x in m.group(2).split(".") if x[:1].isupper())
        cls_re = re.compile(r"\b(" + "|".join(sorted(classes)) + r")\b") if classes else None
        lines = []
        for i, l in enumerate(src, 1):
            if is_comment(l) or re.match(r"\s*(import|package)\s", l):
                continue
            if re.search(rf"\b({pkg_re})\.", l):
                lines.append((i, l.strip()[:200], "qualified"))
            elif cls_re and cls_re.search(l):
                lines.append((i, l.strip()[:200], "class_use"))
        if lines:
            out[path] = lines
    return out


def config_lines(repo, commit, pattern, paths):
    out = {}
    for h in git(repo, "grep", "-n", "-i", "-E", pattern, commit, "--", *paths).splitlines():
        _, path, line, text = h.split(":", 3)
        if is_main(path):
            out.setdefault(path, []).append((int(line), text.strip()[:200], "config"))
    return out


def main():
    cases = {c["case"]: c for c in json.load(open(P("fix_mining", "cases.json"), encoding="utf-8"))}
    step1 = json.load(open(P("coverage", "affected_sites.json"), encoding="utf-8"))
    out, rows = {}, []
    for n in sorted(cases):
        c = cases[n]; s1 = step1[str(n)]
        repo = P("fix_mining", "repos", c["repo"])
        if c["artifact"] in CONFIG:
            found = config_lines(repo, c["id"], *CONFIG[c["artifact"]])
        else:
            found = library_lines(repo, c["id"], PACKAGES[c["artifact"]])
        s1_main = [(s["path"], s["line"]) for s in s1["sites"] if s["side"] == "main"]
        lines = []
        for path, ls in sorted(found.items()):
            for line, text, kind in ls:
                near = any(p == path and abs(line - q) <= 3 for p, q in s1_main)
                lines.append(dict(path=path, line=line, text=text, kind=kind, status="in_step1" if near else "candidate"))
        # step-1 main sites in files this search never saw (the two searches disagree on the file)
        seen = {l["path"] for l in lines}
        only_step1 = sorted({p for p, _ in s1_main if p not in seen})
        out[n] = dict(case=n, scope=s1["scope"], artifact=c["artifact"], files=len(found), lines=lines,
                      step1_files_not_found_here=only_step1)
        rows.append(dict(case=n, project=c["slug"], artifact=c["artifact"], scope=s1["scope"], library_files=len(found),
                         library_lines=len(lines), in_step1=sum(l["status"] == "in_step1" for l in lines),
                         candidates=sum(l["status"] == "candidate" for l in lines),
                         candidate_files=len({l["path"] for l in lines if l["status"] == "candidate"}),
                         step1_main_sites=len(s1_main), step1_files_not_found_here=len(only_step1)))
    json.dump(out, open(P("coverage", "second_search.json"), "w", encoding="utf-8"), indent=1)
    with open(P("coverage", "second_search_summary.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} cases -> coverage/second_search.json, coverage/second_search_summary.csv")


if __name__ == "__main__":
    main()
