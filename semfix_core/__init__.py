"""Core importable services for SemFix (KB retrieval, repo context, patch utils, Docker harness)."""

import os
from pathlib import Path


def resolve_root(root: str | os.PathLike | None = None) -> Path:
    """Resolve the SemFix research repository root."""
    if root:
        return Path(root).expanduser().resolve()
    env_root = os.environ.get("SEMFIX_ROOT")
    if env_root:
        return Path(env_root).expanduser().resolve()
    return Path(__file__).resolve().parent.parent
