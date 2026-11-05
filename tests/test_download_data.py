"""Tests for src/download_data.py: checksums, manifest verification, safe extraction, schema.

No network access: everything runs on small synthetic files in tmp_path.
"""

import hashlib
import io
import tarfile
import zipfile
from pathlib import Path

import pandas as pd
import pytest

from src import download_data as dd


def test_pinned_revision_is_full_commit_hash() -> None:
    assert len(dd.HF_REVISION) == 40
    int(dd.HF_REVISION, 16)
    assert set(dd.SPLIT_FILES) == {"valid", "test"}
    assert not any("train" in f.filename for f in dd.SPLIT_FILES.values())
    assert all(f.filename.startswith("python/") and f.sha256 for f in dd.SPLIT_FILES.values())


def test_sha256_file(tmp_path: Path) -> None:
    p = tmp_path / "x.bin"
    p.write_bytes(b"hello" * 1000)
    assert dd.sha256_file(p, chunk_size=7) == hashlib.sha256(b"hello" * 1000).hexdigest()


def test_verify_file_ok_and_mismatch(tmp_path: Path) -> None:
    data_dir = tmp_path / "data"
    f = data_dir / "raw" / "a.parquet"
    f.parent.mkdir(parents=True)
    f.write_bytes(b"abc")
    manifest = data_dir / "MANIFEST.json"
    key = dd.manifest_key(f, data_dir)
    assert key == "raw/a.parquet"
    dd.write_manifest({"files": {key: {"sha256": dd.sha256_file(f)}}}, manifest)
    assert dd.verify_file(f, manifest, data_dir) == hashlib.sha256(b"abc").hexdigest()

    f.write_bytes(b"abd")  # tampered
    with pytest.raises(dd.ChecksumError, match="mismatch"):
        dd.verify_file(f, manifest, data_dir)


def test_verify_file_unrecorded(tmp_path: Path) -> None:
    f = tmp_path / "b.txt"
    f.write_text("x")
    with pytest.raises(dd.ChecksumError, match="not recorded"):
        dd.verify_file(f, tmp_path / "MANIFEST.json", tmp_path)


@pytest.mark.parametrize(
    ("name", "ok"),
    [
        ("dir/file.csv", True),
        ("file.csv", True),
        ("/etc/passwd", False),
        ("../evil.txt", False),
        ("a/../../evil.txt", False),
        ("a\\..\\evil.txt", False),
        ("C:/evil.txt", False),
        ("", False),
    ],
)
def test_is_safe_member(name: str, ok: bool) -> None:
    assert dd.is_safe_member(name) is ok


def _zip(path: Path, members: dict[str, bytes]) -> Path:
    with zipfile.ZipFile(path, "w") as zf:
        for name, data in members.items():
            zf.writestr(name, data)
    return path


def test_safe_extract_zip(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    archive = _zip(tmp_path / "ok.zip", {"q/queries.csv": b"a,b\n"})
    dd.safe_extract(archive, raw / "out", raw_dir=raw)
    assert (raw / "out" / "q" / "queries.csv").read_bytes() == b"a,b\n"


def test_safe_extract_rejects_traversal_and_extracts_nothing(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    archive = _zip(tmp_path / "bad.zip", {"good.txt": b"1", "../evil.txt": b"2"})
    with pytest.raises(ValueError, match="unsafe"):
        dd.safe_extract(archive, raw / "out", raw_dir=raw)
    assert not (tmp_path / "evil.txt").exists()
    assert not (raw / "out" / "good.txt").exists()


def test_safe_extract_rejects_dest_outside_raw(tmp_path: Path) -> None:
    archive = _zip(tmp_path / "ok.zip", {"a.txt": b"1"})
    with pytest.raises(ValueError, match="not under"):
        dd.safe_extract(archive, tmp_path / "elsewhere", raw_dir=tmp_path / "raw")


def test_safe_extract_rejects_tar_symlink(tmp_path: Path) -> None:
    archive = tmp_path / "bad.tar.gz"
    with tarfile.open(archive, "w:gz") as tf:
        info = tarfile.TarInfo("link")
        info.type = tarfile.SYMTYPE
        info.linkname = "/etc/passwd"
        tf.addfile(info)
    with pytest.raises(ValueError, match="unsafe"):
        dd.safe_extract(archive, tmp_path / "raw" / "out", raw_dir=tmp_path / "raw")


def test_safe_extract_tar_ok(tmp_path: Path) -> None:
    archive = tmp_path / "ok.tar.gz"
    with tarfile.open(archive, "w:gz") as tf:
        data = b"hello"
        info = tarfile.TarInfo("d/f.txt")
        info.size = len(data)
        tf.addfile(info, io.BytesIO(data))
    raw = tmp_path / "raw"
    dd.safe_extract(archive, raw / "out", raw_dir=raw)
    assert (raw / "out" / "d" / "f.txt").read_bytes() == b"hello"


def test_to_internal_schema() -> None:
    raw = pd.DataFrame(
        {
            "repository_name": ["u/r", "v/s"],
            "func_path_in_repository": ["a.py", "b.py"],
            "func_name": ["f", "C.g"],
            "whole_func_string": ['def f():\n    """Doc."""\n    return 1', "def g(self): pass"],
            "language": ["python", "python"],
            "func_code_string": ["x", "y"],
            "func_documentation_string": ["Doc.", ""],
            "func_code_url": ["https://github.com/u/r/a.py#L1", "https://github.com/v/s/b.py#L2"],
        }
    )
    df = dd.to_internal_schema(raw, "valid")
    assert list(df.columns) == dd.SCHEMA
    assert df["id"].tolist() == ["valid-000000", "valid-000001"]
    assert (df["split"] == "valid").all()
    assert df.loc[0, "code"] == raw.loc[0, "whole_func_string"]  # unchanged, docstring kept
    assert df.loc[1, "docstring"] == ""


def test_to_internal_schema_missing_column() -> None:
    with pytest.raises(KeyError):
        dd.to_internal_schema(pd.DataFrame({"func_name": ["f"]}), "test")
