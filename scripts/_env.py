#!/usr/bin/env python3
"""
Shared environment loader for scripts/.
Reads .env from the repo root (two levels up from this file).
No external dependencies — pure stdlib.

Usage in any script:
    from _env import OWNER, REPO, REPO_FULL, PROJECT_ID, PROJECT_NUMBER
"""

import os
from pathlib import Path

# Locate repo root (.env sits alongside README-agent.md)
_ROOT = Path(__file__).resolve().parent.parent
_ENV_FILE = _ROOT / ".env"


def _load_env(path: Path) -> None:
    """Parse a .env file and populate os.environ for keys not already set."""
    if not path.exists():
        raise FileNotFoundError(
            f".env not found at {path}\n"
            "Copy .env.example to .env and fill in your project values."
        )
    with path.open() as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            os.environ.setdefault(key, value)


_load_env(_ENV_FILE)


def _require(key: str) -> str:
    val = os.environ.get(key, "")
    if not val:
        raise EnvironmentError(f"Required env var '{key}' is not set in .env")
    return val


OWNER          = _require("GH_OWNER")
REPO           = _require("GH_REPO")
REPO_FULL      = _require("GH_REPO_FULL")
PROJECT_ID     = _require("GH_PROJECT_ID")
PROJECT_NUMBER = int(_require("GH_PROJECT_NUMBER"))
