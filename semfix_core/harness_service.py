"""Hardened, importable Docker & local Maven repair evaluation harness (v2.3)."""

from __future__ import annotations

import csv
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path
from typing import Any

from . import resolve_root
from .patch_utils import inspect_patch_stats, normalize_unified_diff

HARNESS_VERSION = "v2.3-mcp"

COMMAND_BY_CASE = {
    163: "mvn clean test -B -pl json -am",
    168: "mvn clean test -B -pl json -am",
}

NETWORK_RE = re.compile(
    r"Unknown host|UnknownHostException|Network is unreachable|Temporary failure in name resolution|No route to host|"
    r"Connection timed out|Connect to \S+ failed|failed to resolve reference|Could not transfer artifact|"
    r"Error response from daemon: .*(?:timeout|dial tcp|i/o timeout)"
)

PRE_RELEASE_QUALIFIERS = {
    "alpha": -4,
    "a": -4,
    "beta": -3,
    "b": -3,
    "milestone": -2,
    "m": -2,
    "rc": -1,
    "cr": -1,
    "snapshot": -5,
    "final": 0,
    "ga": 0,
    "release": 0,
    "jre": 0,
    "": 0,
}


def vkey(version: str) -> tuple[tuple[int, ...], int, str]:
    """Maven-aware version sort key: handles pre-release qualifiers (2.0.0-alpha1 < 2.0.0)."""
    raw = (version or "").strip()
    m = re.match(r"^(\d+(?:\.\d+)*)(?:[.\-_]?([A-Za-z][A-Za-z0-9._-]*))?$", raw)
    if not m:
        nums = tuple(int(x) for x in re.findall(r"\d+", raw))
        return (nums, 0, raw.lower())
    nums = tuple(int(x) for x in m.group(1).split("."))
    qual_raw = (m.group(2) or "").lower()
    qual_prefix = re.match(r"([a-z]+)", qual_raw).group(1) if qual_raw else ""
    rank = PRE_RELEASE_QUALIFIERS.get(qual_prefix, 0)
    qual_norm = "" if qual_prefix in ("final", "ga", "release", "") else qual_raw
    return (nums, rank, qual_norm)


def _same_class(a: str, b: str) -> bool:
    return a == b or a.endswith("." + b) or b.endswith("." + a)


def _docker_available() -> tuple[bool, str]:
    if not shutil.which("docker"):
        return False, "Docker CLI (`docker`) is not installed or not on PATH."
    proc = subprocess.run(["docker", "info", "--format", "{{.ServerVersion}}"], capture_output=True, text=True)
    if proc.returncode != 0:
        return False, f"Docker daemon is not running: {(proc.stderr or proc.stdout).strip()}"
    return True, proc.stdout.strip()


def error_excerpt(lines: list[str], limit: int = 60) -> str:
    keep: list[str] = []
    for i, ln in enumerate(lines):
        if re.search(
            r"<<< (FAILURE|ERROR)!|COMPILATION ERROR|\[ERROR\] /|error: (patch failed|corrupt patch|while searching)|APPLY_FAILED",
            ln,
        ):
            keep.extend(lines[i : i + 6])
        if len(keep) >= limit:
            break
    return "\n".join(keep[:limit])


class HarnessService:
    """Evaluates candidate patches via BUMP Docker containers (or local Maven in REAL_WORLD mode)."""

    def __init__(self, root: str | os.PathLike | None = None) -> None:
        self.root = resolve_root(root)
        h_scripts = str(self.root / "harness" / "scripts")
        if h_scripts not in sys.path:
            sys.path.insert(0, h_scripts)
        from build_pre_baselines import parse as parse_maven_log, read as read_maven_log

        self._parse = parse_maven_log
        self._read = read_maven_log
        self.cases = {
            c["case"]: c
            for c in json.loads((self.root / "fix_mining" / "cases.json").read_text(encoding="utf-8"))
        }
        self.baselines = json.loads(
            (self.root / "harness" / "baselines" / "pre_tests.json").read_text(encoding="utf-8")
        )
        self.failing_tests = json.loads(
            (self.root / "fix_mining" / "failing_tests.json").read_text(encoding="utf-8")
        )
        with open(self.root / "fix_mining" / "fixes_v1.0" / "fix_index.csv", encoding="utf-8") as fh:
            self.fix_index = {int(r["case_number"]): r for r in csv.DictReader(fh)}

    def judge_log(
        self,
        case_number: int,
        log_path: str | os.PathLike,
        *,
        strict_test_counts: bool = False,
    ) -> dict[str, Any]:
        """Pure log-judging function (v2.3 rules): anchored BUILD, pre-release-safe vkey, REF metric."""
        c = self.cases[case_number]
        base = self.baselines[str(case_number)]
        cmd = COMMAND_BY_CASE.get(case_number, "mvn clean test -B")
        restricted = "-pl " in cmd
        dep = f"{c['group']}:{c['artifact']}"

        lines = self._read(str(log_path))
        idx = lambda tag: next((i for i, l in enumerate(lines) if tag in l), None)
        b0, t0 = idx("=== BUILD ==="), idx("=== DEPENDENCY TREE ===")
        build = lines[b0:t0] if b0 is not None else []
        tree = lines[t0:] if t0 is not None else []

        checks: dict[str, bool | None] = {}
        notes: list[str] = []
        checks["APPLIES"] = any(l.strip() == "APPLY_OK" for l in lines)

        # Anchor BUILD status to Maven's own [INFO] BUILD line and take the final one (handles plugin tests printing BUILD SUCCESS)
        anchored = [m.group(1) for l in build for m in [re.match(r"^\[INFO\]\s+BUILD (SUCCESS|FAILURE)\b", l)] if m]
        if anchored:
            status = anchored[-1]
        else:
            fallback = [m.group(1) for l in build for m in [re.search(r"BUILD (SUCCESS|FAILURE)", l)] if m]
            status = fallback[-1] if fallback else "NONE"
        mex_list = [m.group(1) for l in build for m in [re.search(r"MAVEN_EXIT=(\d+)", l)] if m]
        mex = mex_list[-1] if mex_list else ""
        checks["BUILD"] = status == "SUCCESS" and mex == "0"

        run_mods = self._parse(build)
        run_classes = {k: v for m in run_mods.values() for k, v in m["classes"].items()}
        total = [
            sum(
                (m["aggregate"] or [sum(x[i] for x in m["classes"].values()) for i in range(4)])[i]
                for m in run_mods.values()
            )
            for i in range(4)
        ]

        def class_result(name: str) -> list[int] | None:
            hit = [v for k, v in run_classes.items() if _same_class(k, name)]
            return hit[0] if hit else None

        targets = [t for t in self.failing_tests[str(case_number)]["classes"] if t != "TestSuite"]
        target_detail: dict[str, str] = {}
        for t in targets:
            v = class_result(t)
            target_detail[t] = (
                "did not run"
                if v is None
                else ("passed" if v[0] > 0 and v[1] == v[2] == 0 else f"failed {v[1]}F/{v[2]}E")
            )
        if targets:
            checks["TARGET_FIXED"] = all(s == "passed" for s in target_detail.values())
        else:
            checks["TARGET_FIXED"] = total[0] > 0 and total[1] == total[2] == 0
            notes.append(
                "no failing-class names recorded for this case; TARGET_FIXED uses the whole run (tests ran, 0 failures/errors)"
            )

        built = set(run_mods)
        regress, fewer, skipped_mods = [], [], []
        for mod, m in base["modules"].items():
            if restricted and mod not in built:
                skipped_mods.append(mod)
                continue
            if not m["classes"] and m["aggregate"]:
                r = run_mods.get(mod, {}).get("aggregate")
                if not r:
                    regress.append(f"{mod}: module did not run tests")
                elif r[1] or r[2]:
                    regress.append(f"{mod}: {r[1]}F/{r[2]}E")
                elif r[0] < m["aggregate"][0]:
                    msg = f"{mod}: {r[0]} < PRE {m['aggregate'][0]} tests"
                    fewer.append(msg)
                    if strict_test_counts:
                        regress.append(msg)
                continue
            for k, v in m["classes"].items():
                if not (v[0] > 0 and v[1] == v[2] == 0):
                    continue
                r = class_result(k)
                if r is None:
                    regress.append(f"{k}: did not run")
                elif r[1] or r[2]:
                    regress.append(f"{k}: {r[1]}F/{r[2]}E")
                elif r[0] < v[0]:
                    msg = f"{k}: {r[0]} < PRE {v[0]} tests"
                    fewer.append(msg)
                    if strict_test_counts:
                        regress.append(msg)
        checks["NO_REGRESSION"] = not regress
        if skipped_mods:
            notes.append(f"PRE modules outside restricted build ({cmd}) not checked: {len(skipped_mods)}")

        tree_ok = any(re.search(r"TREE(_RETRY)?_EXIT=0", l) for l in tree)
        scope = (lines[:t0] if t0 is not None else lines) + ([] if tree_ok else tree)
        network = sorted(
            {
                m.group(0)[:80]
                for l in scope
                if re.match(r"\[(ERROR|WARNING)\]|docker: |Unable to find image", l)
                for m in [NETWORK_RE.search(l)]
                if m
            }
        )
        resolved = sorted(
            {
                m.group(1)
                for l in tree
                for m in [re.search(re.escape(dep) + r":[\w-]+:([\w.\-]+)(?::[\w]+)?", l)]
                if m
            }
        )
        if resolved:
            checks["UPDATE_KEPT"] = all(vkey(v) >= vkey(c["new"]) for v in resolved)
        elif tree_ok:
            checks["UPDATE_KEPT"] = False
            notes.append(f"{dep} absent from successful dependency:tree (dependency removed)")
        else:
            checks["UPDATE_KEPT"] = None
            notes.append("dependency:tree failed twice (plain and pinned 3.6.1); UPDATE_KEPT unknown")

        # REF (Repair Effectiveness Fraction): fraction of target failing classes now passing when NO_REGRESSION & UPDATE_KEPT hold
        if checks["APPLIES"] and checks["NO_REGRESSION"] and checks["UPDATE_KEPT"] is True:
            if targets:
                fixed_cnt = sum(1 for s in target_detail.values() if s == "passed")
                ref_score = round(fixed_cnt / len(targets), 4)
            else:
                ref_score = 1.0 if checks["TARGET_FIXED"] else 0.0
        else:
            ref_score = 0.0

        compile_error = any(
            "COMPILATION ERROR" in l or re.search(r"\[ERROR\] /\S+\.java:\[\d+", l) for l in build
        )
        test_only_failure = bool(
            checks["APPLIES"]
            and checks["UPDATE_KEPT"] is not False
            and not compile_error
            and (not checks["BUILD"] or not checks["TARGET_FIXED"] or not checks["NO_REGRESSION"])
            and total[0] > 0
            and (total[1] + total[2]) > 0
        )
        if network:
            notes.append("network errors in this run: " + "; ".join(network[:3]))

        return {
            "network": network,
            "checks": checks,
            "notes": notes,
            "status": status,
            "mex": mex,
            "total": total,
            "target_detail": target_detail,
            "regress": regress,
            "fewer": fewer,
            "resolved": resolved,
            "ref": ref_score,
            "test_only_failure": test_only_failure,
            "error_excerpt": error_excerpt(lines),
        }

    @staticmethod
    def verdict_of(ev: dict[str, Any]) -> str:
        vals = list(ev["checks"].values())
        if all(v is True for v in vals):
            return "REPAIRED"
        if ev.get("network"):
            return "INCONCLUSIVE"
        if any(v is False for v in vals):
            return "NOT_REPAIRED"
        return "INCONCLUSIVE"

    def evaluate_benchmark_patch(
        self,
        *,
        case_number: int,
        patch_text: str,
        label: str,
        keep_image: bool = False,
        flaky_reruns: int = 1,
        timeout_seconds: int = 600,
        strict_test_counts: bool = False,
        include_reference_overlap: bool = False,
    ) -> dict[str, Any]:
        """Evaluate a candidate unified diff on the case's BUMP BREAKING Docker image."""
        if case_number not in self.cases:
            raise ValueError(f"Unknown behavioral case_number: {case_number}")

        docker_ok, docker_msg = _docker_available()
        if not docker_ok:
            return {
                "case": case_number,
                "verdict": "INCONCLUSIVE",
                "inconclusive_reason": "docker_unavailable",
                "error": docker_msg,
                "checks": {},
                "failed_checks": [],
                "ref": 0.0,
            }

        c = self.cases[case_number]
        base = self.baselines[str(case_number)]
        ref = self.fix_index[case_number]
        norm_patch = normalize_unified_diff(patch_text)

        cmd = COMMAND_BY_CASE.get(case_number, "mvn clean test -B")
        pl = " -pl json -am" if "-pl " in cmd else ""
        dep = f"{c['group']}:{c['artifact']}"
        tree_cmd = f"mvn -B -DskipTests{pl} test-compile dependency:tree -Dincludes={dep}"
        tree_pinned = (
            f"mvn -B -DskipTests{pl} test-compile "
            f"org.apache.maven.plugins:maven-dependency-plugin:3.6.1:tree -Dincludes={dep}"
        )

        safe_label = re.sub(r"[^A-Za-z0-9._-]", "_", label)
        out_dir = self.root / "harness" / "runs" / safe_label
        out_dir.mkdir(parents=True, exist_ok=True)
        patch_path = out_dir / f"case{case_number}.patch"
        patch_path.write_text(norm_patch, encoding="utf-8", newline="\n")

        img = f"ghcr.io/chains-project/breaking-updates:{c['id']}-breaking"
        had = bool(subprocess.run(["docker", "images", "-q", img], capture_output=True, text=True).stdout.strip())
        if not had:
            subprocess.run(["docker", "pull", "-q", img], capture_output=True, text=True)

        script = (
            "exec 2>&1; cat > /tmp/candidate.patch; echo '=== GIT APPLY CHECK ==='; "
            "if git apply --check -v /tmp/candidate.patch && git apply -v /tmp/candidate.patch; "
            "then echo APPLY_OK; else echo APPLY_FAILED; exit 3; fi; "
            f"echo '=== BUILD ==='; {cmd}; echo MAVEN_EXIT=$?; "
            f"echo '=== DEPENDENCY TREE ==='; {tree_cmd}; rc=$?; echo TREE_EXIT=$rc; "
            f"if [ $rc -ne 0 ]; then echo '=== DEPENDENCY TREE RETRY ==='; {tree_pinned}; echo TREE_RETRY_EXIT=$?; fi"
        )

        def run_once(attempt_idx: int) -> tuple[Path, int, bool]:
            log_file = out_dir / (f"case{case_number}.log" if attempt_idx == 1 else f"case{case_number}_attempt{attempt_idx}.log")
            cname = f"semfix-{uuid.uuid4().hex[:8]}-c{case_number}-a{attempt_idx}"
            start = datetime.datetime.now()
            timed_out = False
            with open(patch_path, "rb") as pin, open(log_file, "wb") as lout:
                try:
                    subprocess.run(
                        ["docker", "run", "--rm", "-i", "--name", cname, "--entrypoint", "sh", img, "-c", script],
                        stdin=pin,
                        stdout=lout,
                        stderr=subprocess.STDOUT,
                        timeout=timeout_seconds,
                    )
                except subprocess.TimeoutExpired:
                    timed_out = True
                    subprocess.run(["docker", "rm", "-f", cname], capture_output=True)
                    lout.write(f"\n=== TIMEOUT after {timeout_seconds}s ===\n".encode("utf-8"))
            secs = round((datetime.datetime.now() - start).total_seconds())
            return log_file, secs, timed_out

        attempts: list[dict[str, Any]] = []
        log_file, secs, timed_out = run_once(1)
        ev = self.judge_log(case_number, log_file, strict_test_counts=strict_test_counts)
        if timed_out:
            ev["checks"]["BUILD"] = False
            ev["notes"].append(f"container timed out after {timeout_seconds}s")
        attempts.append(
            {
                "attempt": 1,
                "log": os.path.relpath(log_file, self.root),
                "seconds": secs,
                "timed_out": timed_out,
                "verdict": self.verdict_of(ev),
                "failed": [k for k, v in ev["checks"].items() if v is False],
                "regressions": ev["regress"][:20],
            }
        )
        for k in range(flaky_reruns):
            if not timed_out and self.verdict_of(ev) == "NOT_REPAIRED" and ev["test_only_failure"]:
                log_file, s2, timed_out = run_once(k + 2)
                secs += s2
                ev = self.judge_log(case_number, log_file, strict_test_counts=strict_test_counts)
                if timed_out:
                    ev["checks"]["BUILD"] = False
                    ev["notes"].append(f"container timed out after {timeout_seconds}s")
                attempts.append(
                    {
                        "attempt": k + 2,
                        "log": os.path.relpath(log_file, self.root),
                        "seconds": s2,
                        "timed_out": timed_out,
                        "verdict": self.verdict_of(ev),
                        "failed": [x for x, v in ev["checks"].items() if v is False],
                        "regressions": ev["regress"][:20],
                    }
                )

        if not had and not keep_image:
            subprocess.run(["docker", "rmi", img], capture_output=True)

        verdict = self.verdict_of(ev)
        flaky = len(attempts) > 1 and verdict == "REPAIRED"
        info = inspect_patch_stats(norm_patch)
        info["classes_with_fewer_tests_than_pre"] = ev["fewer"][:20]

        if include_reference_overlap and ref["reference_group"] in ("DEVELOPER_FIX", "DERIVED_MINIMAL_FIX"):
            rp = (self.root / "fix_mining" / "fixes_v1.0" / ref["patch"]).read_text(encoding="utf-8", errors="replace")
            rfiles = set(re.findall(r"^diff --git a/(\S+) b/", rp, re.M))
            files = info["files_changed"]
            info["reference_fix_file_overlap"] = (
                round(len(rfiles & set(files)) / len(rfiles | set(files)), 3) if files else 0.0
            )
            info["identical_to_reference_fix"] = norm_patch.strip() == rp.replace("\r\n", "\n").strip()

        checks = {k: ("UNKNOWN" if v is None else v) for k, v in ev["checks"].items()}
        res = {
            "case": case_number,
            "case_id": c["id"],
            "label": safe_label,
            "harness_version": HARNESS_VERSION,
            "patch": os.path.relpath(patch_path, self.root),
            "date": datetime.date.today().isoformat(),
            "verdict": verdict,
            "inconclusive_reason": (
                ("network" if ev.get("network") else "dependency tree unavailable")
                if verdict == "INCONCLUSIVE"
                else ""
            ),
            "flaky": flaky,
            "ref": ev["ref"],
            "attempts": attempts,
            "checks": checks,
            "failed_checks": [k for k, v in ev["checks"].items() if v is False],
            "command": cmd,
            "tree_command": tree_cmd,
            "seconds": secs,
            "build": {
                "status": ev["status"],
                "maven_exit": ev["mex"],
                "tests": ev["total"][0],
                "failures": ev["total"][1],
                "errors": ev["total"][2],
                "skipped": ev["total"][3],
            },
            "pre_baseline": base["total"],
            "target_classes": ev["target_detail"],
            "regressions": ev["regress"][:50],
            "regression_count": len(ev["regress"]),
            "dependency": dep,
            "new_version": c["new"],
            "resolved_versions": ev["resolved"],
            "info": info,
            "notes": ev["notes"],
            "error_excerpt": ev["error_excerpt"],
            "log": attempts[-1]["log"],
            "image": img,
        }
        (out_dir / f"case{case_number}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
        return res

    def evaluate_local_maven_patch(
        self,
        *,
        repo_path: str,
        patch_text: str,
        dependency: str,
        new_version: str,
        test_command: str = "mvn test -B",
        timeout_seconds: int = 600,
    ) -> dict[str, Any]:
        """REAL_WORLD mode verifier: copies repo into a temp dir, applies patch, runs mvn test + dependency:tree."""
        if not shutil.which("mvn"):
            return {
                "verdict": "INCONCLUSIVE",
                "inconclusive_reason": "maven_unavailable",
                "error": "Maven (`mvn`) is not installed or not on PATH.",
            }
        src = Path(repo_path).expanduser().resolve()
        if not src.exists():
            return {"verdict": "NOT_REPAIRED", "error": f"Repo path not found: {src}"}

        norm_patch = normalize_unified_diff(patch_text)
        with tempfile.TemporaryDirectory(prefix="semfix_local_mvn_") as tmp:
            work = Path(tmp) / "repo"
            shutil.copytree(src, work, symlinks=True, ignore=shutil.ignore_patterns("target", ".idea"))
            pf = work / ".semfix_candidate.patch"
            pf.write_text(norm_patch, encoding="utf-8", newline="\n")

            ap = subprocess.run(
                ["git", "apply", "--check", "-v", str(pf)],
                cwd=work,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            if ap.returncode != 0:
                return {
                    "verdict": "NOT_REPAIRED",
                    "checks": {"APPLIES": False, "BUILD": False, "UPDATE_KEPT": None},
                    "failed_checks": ["APPLIES"],
                    "error_excerpt": (ap.stdout + "\n" + ap.stderr).strip()[:3000],
                }
            subprocess.run(["git", "apply", str(pf)], cwd=work, check=True, capture_output=True)

            try:
                build = subprocess.run(
                    test_command,
                    shell=True,
                    cwd=work,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=timeout_seconds,
                )
            except subprocess.TimeoutExpired:
                return {
                    "verdict": "NOT_REPAIRED",
                    "checks": {"APPLIES": True, "BUILD": False, "UPDATE_KEPT": None},
                    "failed_checks": ["BUILD"],
                    "error_excerpt": f"Maven command timed out after {timeout_seconds}s.",
                }

            build_lines = (build.stdout + "\n" + build.stderr).splitlines()
            build_ok = build.returncode == 0 and any(
                re.match(r"^\[INFO\]\s+BUILD SUCCESS\b", l) for l in build_lines
            )
            tree = subprocess.run(
                ["mvn", "-B", "-DskipTests", "test-compile", "dependency:tree", f"-Dincludes={dependency}"],
                cwd=work,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout_seconds,
            )
            tree_lines = (tree.stdout + "\n" + tree.stderr).splitlines()
            resolved = sorted(
                {
                    m.group(1)
                    for l in tree_lines
                    for m in [re.search(re.escape(dependency) + r":[\w-]+:([\w.\-]+)(?::[\w]+)?", l)]
                    if m
                }
            )
            if resolved:
                update_kept: bool | None = all(vkey(v) >= vkey(new_version) for v in resolved)
            elif tree.returncode == 0:
                update_kept = False
            else:
                update_kept = None

            checks = {"APPLIES": True, "BUILD": build_ok, "UPDATE_KEPT": update_kept}
            verdict = "REPAIRED" if (build_ok and update_kept is True) else ("NOT_REPAIRED" if (not build_ok or update_kept is False) else "INCONCLUSIVE")
            return {
                "verdict": verdict,
                "checks": checks,
                "failed_checks": [k for k, v in checks.items() if v is False],
                "dependency": dependency,
                "new_version": new_version,
                "resolved_versions": resolved,
                "stats": inspect_patch_stats(norm_patch),
                "error_excerpt": error_excerpt(build_lines),
            }
