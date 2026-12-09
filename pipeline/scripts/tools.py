"""Agentic tool, optional guards and the A-D presets for the repair pipeline (handbook Phase 6 / 8.1).

READ_FILE (conditions C and D only)
  The model may answer with lines `READ_FILE: <path relative to the repository root>` instead of a patch.
  Rules, all enforced here and tested in tests/test_pipeline_tools.py:
    * a request costs ONE attempt (the handbook's rule), so cost stays bounded and comparable;
    * at most MAX_FILES_PER_REQUEST files per request, MAX_FILE_CHARS per file, MAX_TOTAL_CHARS per case;
    * read-only, and only files that exist at the breaking commit (Repo.files); absolute paths, `..`,
      backslashes and Windows drive letters are refused; binary-looking files are refused;
    * the checker is never run for a request (nothing was changed).

Strict guards (optional variant, OFF by default)
  The handbook blocks any patch that edits pom.xml / build files or src/test/. Our default allows those edits (many real
  developer fixes need them) and judges the result with the five harness checks. `check_guards` reproduces the
  handbook's blocking for a "strict" variant that can be reported next to the default. `edit_flags` records, for every
  patch, whether it edits tests or build files, so the blind audit can look at each of them.

Presets
  A single, no RAG | B single + RAG | C agentic, no RAG | D agentic + RAG  (handbook 2x2 design).
"""
import re

MAX_FILES_PER_REQUEST = 3
MAX_FILE_CHARS = 20000
MAX_TOTAL_CHARS = 40000

PRESETS = {
    "A": dict(condition="no_rag", attempts=1, agentic=False),
    "B": dict(condition="rag", attempts=1, agentic=False),
    "C": dict(condition="no_rag", attempts=5, agentic=True),
    "D": dict(condition="rag", attempts=5, agentic=True),
}

_REQ = re.compile(r"^READ_FILE:[ \t]*(\S+)[ \t]*$", re.M)
_BLOCKED_WINDOWS = re.compile(r"^[A-Za-z]:")


def parse_file_requests(text):
    """Paths requested with `READ_FILE: path` lines (first MAX_FILES_PER_REQUEST, duplicates removed)."""
    if not text:
        return []
    return list(dict.fromkeys(_REQ.findall(text)))[:MAX_FILES_PER_REQUEST]


def safe_path(path):
    """Return the normalised relative path, or None if it could leave the repository."""
    p = path.strip().strip("`'\"")
    if not p or "\\" in p or p.startswith("/") or _BLOCKED_WINDOWS.match(p):
        return None
    parts = p.split("/")
    if ".." in parts or "" in parts[:-1]:        # '..' escapes the repo; an empty segment means '//'
        return None
    return "/".join(x for x in parts if x not in (".", ""))


def read_files(repo, requested, used_chars=0):
    """Serve a READ_FILE request. Returns (served, refused, used_chars): served = [(path, text)], refused = [(path, why)]."""
    served, refused = [], []
    known = set(repo.files)
    for raw in requested[:MAX_FILES_PER_REQUEST]:
        p = safe_path(raw)
        if p is None:
            refused.append((raw, "path not allowed (must be relative to the repository root, no '..')")); continue
        if p not in known:
            refused.append((raw, "no such file at the breaking commit")); continue
        text = repo.show(p)
        if text is None:
            refused.append((raw, "not a regular file")); continue
        if "\x00" in text[:2000]:
            refused.append((raw, "binary file")); continue
        room = MAX_TOTAL_CHARS - used_chars
        if room <= 0:
            refused.append((raw, f"file budget for this case used up ({MAX_TOTAL_CHARS} characters)")); continue
        limit = min(MAX_FILE_CHARS, room)
        body = text if len(text) <= limit else text[:limit] + f"\n... (file cut at {limit} characters)"
        used_chars += len(body)
        served.append((p, body))
    return served, refused, used_chars


def tool_feedback(served, refused):
    """Short note shown to the model after a READ_FILE request."""
    parts = []
    if served:
        parts.append("Provided: " + ", ".join(p for p, _ in served) + ".")
    if refused:
        parts.append("Not provided: " + "; ".join(f"{p} ({why})" for p, why in refused) + ".")
    return " ".join(parts)


_TEST_PATH = re.compile(r"(^|/)src/test/|(^|/)test/")
_BUILD_PATH = re.compile(r"(^|/)(pom\.xml|build\.gradle(\.kts)?|settings\.gradle(\.kts)?)$")


def patch_paths(patch):
    """Paths a unified diff modifies (new side; /dev/null skipped)."""
    paths = [m.group(1) for m in re.finditer(r"^\+\+\+ (?:b/)?(\S+)", patch, re.M)]
    paths += [m.group(1) for m in re.finditer(r"^--- (?:a/)?(\S+)", patch, re.M)]
    return sorted({p for p in paths if p != "/dev/null"})


def edit_flags(patch):
    """Whether a patch edits tests or build files (recorded for every attempt; the audit looks at each)."""
    paths = patch_paths(patch)
    return dict(edits_tests=any(_TEST_PATH.search(p) for p in paths),
                edits_build=any(_BUILD_PATH.search(p) for p in paths),
                files=paths)


def check_guards(patch):
    """The handbook's STRICT guards. Returns None if the patch passes, else a dict(error_type, output)."""
    if not patch or "--- " not in patch or "+++ " not in patch or "@@" not in patch:
        return dict(error_type="INVALID_DIFF", output="Not a unified diff (needs ---, +++ and @@).")
    if re.search(r"^\+\+\+ /dev/null", patch, re.M):
        return dict(error_type="FILE_DELETION_BLOCKED", output="Deleting files is not allowed.")
    for p in patch_paths(patch):
        if p.startswith("/") or ".." in p.split("/") or _BLOCKED_WINDOWS.match(p):
            return dict(error_type="UNSAFE_PATH_BLOCKED", output=f"Unsafe path {p}")
        if _TEST_PATH.search(p):
            return dict(error_type="TEST_EDIT_BLOCKED", output=f"Blocked edit of test file {p}. Change production code instead.")
        if _BUILD_PATH.search(p):
            return dict(error_type="BUILD_FILE_BLOCKED", output=f"Blocked edit of build file {p}. Do not change dependency versions.")
    return None
