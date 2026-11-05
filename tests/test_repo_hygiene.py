"""Repository hygiene checks (CLAUDE.md §5.8).

Fails if any git-tracked (or staged) file is larger than 5 MB, lives under data/, has a
forbidden binary/pickle extension, or is a .env file. Run before every commit.
"""

import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
MAX_BYTES = 5 * 1024 * 1024
FORBIDDEN_SUFFIXES = {".npy", ".pt", ".bin", ".safetensors", ".pkl"}


def tracked_files() -> list[str]:
    """Return repo-relative paths of all files in the git index (tracked or staged)."""
    try:
        out = subprocess.run(
            ["git", "ls-files", "-z"],
            cwd=REPO_ROOT,
            check=True,
            capture_output=True,
        ).stdout
    except (FileNotFoundError, subprocess.CalledProcessError) as exc:
        pytest.skip(f"not a git repository or git unavailable: {exc}")
    return [p for p in out.decode("utf-8").split("\0") if p]


def test_no_file_over_5mb() -> None:
    too_big = [
        p
        for p in tracked_files()
        if (REPO_ROOT / p).is_file() and (REPO_ROOT / p).stat().st_size > MAX_BYTES
    ]
    assert not too_big, f"tracked files larger than 5 MB: {too_big}"


def test_nothing_under_data_tracked() -> None:
    under_data = [p for p in tracked_files() if p == "data" or p.startswith("data/")]
    assert not under_data, f"files under data/ are tracked: {under_data}"


def test_no_forbidden_extensions() -> None:
    bad = [p for p in tracked_files() if Path(p).suffix.lower() in FORBIDDEN_SUFFIXES]
    assert not bad, f"tracked files with forbidden extensions: {bad}"


def test_no_env_file_tracked() -> None:
    env = [p for p in tracked_files() if Path(p).name == ".env"]
    assert not env, f".env files are tracked: {env}"
