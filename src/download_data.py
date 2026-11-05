"""Download the CodeSearchNet Python valid/test files from the Hugging Face Hub, pinned to a commit.

Records the SHA-256 of every file in data/MANIFEST.json and verifies it on load. Archives are
extracted only under data/raw/, rejecting absolute paths and ".." members. No remote code is run:
the raw parquet files are read with pyarrow, never through a dataset loading script.

Usage (from the repo root):
    .venv/bin/python -m src.download_data            # download + write interim parquet
"""

from __future__ import annotations

import hashlib
import json
import tarfile
import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
INTERIM_DIR = DATA_DIR / "interim"
MANIFEST_PATH = DATA_DIR / "MANIFEST.json"

# Pinned source (CLAUDE.md §2, §5.3). Commit on `main`, 2026-02-23, "Convert dataset to Parquet
# (#15)". Its python/*.parquet files are byte-identical to refs/convert/parquet @ 7e3332b8.
HF_REPO_ID = "code-search-net/code_search_net"
HF_REVISION = "bd0cf261e357a3eb5c8fba490d23ec1a1cd59555"
CSN_RAW_DIR = RAW_DIR / "code_search_net"


@dataclass(frozen=True)
class RemoteFile:
    """One file to fetch from the pinned Hub revision."""

    filename: str  # path inside the Hub repo
    sha256: str | None  # expected SHA-256 (Hub LFS hash); None = record on first download


# Only the Python valid and test splits; the train split is never downloaded (CLAUDE.md §2).
SPLIT_FILES: dict[str, RemoteFile] = {
    "valid": RemoteFile(
        "python/validation-00000-of-00001.parquet",
        "22eaacb46ed7e74d582409b85692ef63f5a43e99f9395c2eb736b5c8451422bb",
    ),
    "test": RemoteFile(
        "python/test-00000-of-00001.parquet",
        "3167e79ee7f081d825bf97b96d3a6b2d96428b00f6a98125be943384d8afae5f",
    ),
}
CARD_FILE = RemoteFile("README.md", None)

# Source column -> internal column. `code` is the original function including its docstring.
SOURCE_COLUMNS = {
    "repository_name": "repo",
    "func_path_in_repository": "path",
    "func_name": "func_name",
    "func_code_url": "url",
    "whole_func_string": "code",
    "func_documentation_string": "docstring",
}
SCHEMA = ["id", "split", "repo", "path", "func_name", "url", "code", "docstring"]


class ChecksumError(RuntimeError):
    """Raised when a file's SHA-256 does not match the expected or recorded value."""


# --------------------------------------------------------------------------------------------
# Checksums and manifest
# --------------------------------------------------------------------------------------------


def sha256_file(path: Path, chunk_size: int = 1 << 20) -> str:
    """Return the hex SHA-256 of a file, read in chunks."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(chunk_size):
            h.update(chunk)
    return h.hexdigest()


def read_manifest(path: Path = MANIFEST_PATH) -> dict:
    """Load the manifest, or return an empty one if it does not exist."""
    if not path.exists():
        return {"files": {}}
    return json.loads(path.read_text(encoding="utf-8"))


def write_manifest(manifest: dict, path: Path = MANIFEST_PATH) -> None:
    """Write the manifest as pretty, key-sorted JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def manifest_key(path: Path, data_dir: Path = DATA_DIR) -> str:
    """Manifest key of a file: its POSIX path relative to data/."""
    return path.resolve().relative_to(data_dir.resolve()).as_posix()


def verify_file(path: Path, manifest_path: Path = MANIFEST_PATH, data_dir: Path = DATA_DIR) -> str:
    """Check a file against its SHA-256 in the manifest; return the hash or raise ChecksumError."""
    key = manifest_key(path, data_dir)
    entry = read_manifest(manifest_path)["files"].get(key)
    if entry is None:
        raise ChecksumError(f"{key} is not recorded in {manifest_path.name}")
    actual = sha256_file(path)
    if actual != entry["sha256"]:
        raise ChecksumError(f"SHA-256 mismatch for {key}: {actual} != {entry['sha256']}")
    return actual


# --------------------------------------------------------------------------------------------
# Safe archive extraction (CLAUDE.md §5.6). Not needed for the parquet files, kept for any
# archive downloaded later.
# --------------------------------------------------------------------------------------------


def is_safe_member(name: str) -> bool:
    """True if an archive member name is relative and has no '..' component."""
    if not name or name.startswith(("/", "\\")) or (len(name) > 1 and name[1] == ":"):
        return False
    parts = PurePosixPath(name.replace("\\", "/")).parts
    return ".." not in parts


def safe_extract(archive: Path, dest: Path, raw_dir: Path = RAW_DIR) -> list[Path]:
    """Extract a .zip or .tar(.gz) archive into `dest`, which must lie under `raw_dir`.

    Every member is checked first; if any is unsafe (absolute path, '..', link, or device),
    nothing is extracted and ValueError is raised.
    """
    dest = dest.resolve()
    if not dest.is_relative_to(raw_dir.resolve()):
        raise ValueError(f"extraction target {dest} is not under {raw_dir}")
    dest.mkdir(parents=True, exist_ok=True)
    out: list[Path] = []
    if zipfile.is_zipfile(archive):
        with zipfile.ZipFile(archive) as zf:
            names = zf.namelist()
            bad = [n for n in names if not is_safe_member(n)]
            if bad:
                raise ValueError(f"unsafe archive members: {bad[:5]}")
            for n in names:
                target = (dest / n).resolve()
                if not target.is_relative_to(dest):
                    raise ValueError(f"member escapes destination: {n}")
            zf.extractall(dest)
            out = [dest / n for n in names]
    elif tarfile.is_tarfile(archive):
        with tarfile.open(archive) as tf:
            members = tf.getmembers()
            bad = [
                m.name
                for m in members
                if not is_safe_member(m.name) or not (m.isfile() or m.isdir())
            ]
            if bad:
                raise ValueError(f"unsafe archive members: {bad[:5]}")
            tf.extractall(dest, filter="data")
            out = [dest / m.name for m in members]
    else:
        raise ValueError(f"unsupported archive format: {archive}")
    return out


# --------------------------------------------------------------------------------------------
# Download
# --------------------------------------------------------------------------------------------


def download_file(remote: RemoteFile, raw_dir: Path = CSN_RAW_DIR) -> Path:
    """Download one file from the pinned revision over HTTPS, check and record its SHA-256."""
    from huggingface_hub import hf_hub_download  # imported lazily: only needed when downloading

    local = Path(
        hf_hub_download(
            repo_id=HF_REPO_ID,
            filename=remote.filename,
            repo_type="dataset",
            revision=HF_REVISION,
            local_dir=raw_dir,
        )
    )
    digest = sha256_file(local)
    if remote.sha256 is not None and digest != remote.sha256:
        raise ChecksumError(f"{remote.filename}: got {digest}, pinned {remote.sha256}")
    manifest = read_manifest()
    key = manifest_key(local)
    old = manifest["files"].get(key)
    if old is not None and old["sha256"] != digest:
        raise ChecksumError(f"{key} changed since it was recorded: {digest} != {old['sha256']}")
    manifest["files"][key] = {
        "sha256": digest,
        "bytes": local.stat().st_size,
        "source": f"https://huggingface.co/datasets/{HF_REPO_ID}/resolve/{HF_REVISION}/"
        f"{remote.filename}",
        "repo_id": HF_REPO_ID,
        "revision": HF_REVISION,
    }
    write_manifest(manifest)
    return local


def raw_path(split: str, raw_dir: Path = CSN_RAW_DIR) -> Path:
    """Local path of a split's raw parquet file."""
    return raw_dir / SPLIT_FILES[split].filename


# --------------------------------------------------------------------------------------------
# Load + map to the internal schema
# --------------------------------------------------------------------------------------------


def to_internal_schema(raw: pd.DataFrame, split: str) -> pd.DataFrame:
    """Map raw CodeSearchNet columns to the internal schema, unchanged in content.

    `id` is "<split>-<row index in the raw file, 6 digits>", stable for a pinned revision.
    """
    missing = set(SOURCE_COLUMNS) - set(raw.columns)
    if missing:
        raise KeyError(f"raw file lacks columns: {sorted(missing)}")
    df = raw[list(SOURCE_COLUMNS)].rename(columns=SOURCE_COLUMNS).reset_index(drop=True)
    df.insert(0, "split", split)
    df.insert(0, "id", [f"{split}-{i:06d}" for i in range(len(df))])
    for col in SCHEMA[2:]:
        df[col] = df[col].astype("string")
    return df[SCHEMA]


def load_raw_split(split: str, raw_dir: Path = CSN_RAW_DIR) -> pd.DataFrame:
    """Verify a split's raw parquet against the manifest, then read it (Python rows only)."""
    path = raw_path(split, raw_dir)
    verify_file(path)
    raw = pd.read_parquet(path, engine="pyarrow")
    if "language" in raw.columns and not (raw["language"] == "python").all():
        raise ValueError(f"{path.name} contains non-Python rows")
    return raw


def load_interim(split: str, interim_dir: Path = INTERIM_DIR) -> pd.DataFrame:
    """Verify and read data/interim/<split>.parquet."""
    path = interim_dir / f"{split}.parquet"
    verify_file(path)
    return pd.read_parquet(path, engine="pyarrow")


def record_local_file(path: Path, note: str) -> str:
    """Record a file we generated (e.g. interim parquet) in the manifest; return its SHA-256."""
    manifest = read_manifest()
    digest = sha256_file(path)
    manifest["files"][manifest_key(path)] = {
        "sha256": digest,
        "bytes": path.stat().st_size,
        "source": note,
    }
    write_manifest(manifest)
    return digest


def main() -> None:
    """Download the pinned files, then write data/interim/{valid,test}.parquet."""
    download_file(CARD_FILE)
    INTERIM_DIR.mkdir(parents=True, exist_ok=True)
    for split, remote in SPLIT_FILES.items():
        download_file(remote)
        df = to_internal_schema(load_raw_split(split), split)
        out = INTERIM_DIR / f"{split}.parquet"
        df.to_parquet(out, engine="pyarrow", index=False)
        record_local_file(out, f"generated by src/download_data.py from {remote.filename}")
        print(f"{split}: {len(df):,} rows -> {manifest_key(out)}")


if __name__ == "__main__":
    main()
