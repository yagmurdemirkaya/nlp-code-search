"""Tests for src/dense_search.py (synthetic vectors; model tests skip if weights are absent)."""

from __future__ import annotations

import json
import re

import numpy as np
import pytest

import src.dense_search as ds
from src.evaluate import ranks_of_correct_batch


def _unit(x: np.ndarray) -> np.ndarray:
    return (x / np.linalg.norm(x, axis=1, keepdims=True)).astype(np.float32)


# --------------------------------------------------------------------------------------------
# Search
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize("chunk", [1, 3, 7, 1000])
def test_chunked_ranks_equal_full_matrix(chunk: int) -> None:
    rng = np.random.default_rng(42)
    docs = _unit(rng.normal(size=(23, 8)))
    queries = _unit(rng.normal(size=(23, 8)))
    correct = np.arange(23)
    expected = ranks_of_correct_batch(queries @ docs.T, correct)
    got = ds.dense_ranks_of_correct(queries, docs, correct, chunk_size=chunk)
    np.testing.assert_array_equal(got, expected)


def test_ranks_known_example_and_pessimistic_ties() -> None:
    docs = _unit(np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0], [1.0, 0.0]]))  # doc 3 == doc 0
    queries = _unit(np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 0.9]]))
    ranks = ds.dense_ranks_of_correct(queries, docs, np.array([0, 1, 2]))
    # q0: doc 0 ties with doc 3 -> pessimistic rank 2; q1: doc 1 best; q2: doc 2 best.
    np.testing.assert_array_equal(ranks, [2, 1, 1])


def test_unnormalized_input_is_rejected() -> None:
    x = np.ones((3, 4), dtype=np.float32)
    with pytest.raises(ValueError, match="normalized"):
        ds.dense_ranks_of_correct(x, _unit(x), np.arange(3))


def test_top_k_order_and_ties() -> None:
    docs = _unit(np.array([[0.0, 1.0], [1.0, 0.0], [1.0, 1.0], [1.0, 0.0]]))
    idx, scores = ds.top_k(np.array([1.0, 0.0], dtype=np.float32), docs, k=3)
    np.testing.assert_array_equal(idx, [1, 3, 2])  # tie 1/3 broken by lower index
    assert scores[0] == pytest.approx(1.0) and scores[2] == pytest.approx(np.sqrt(0.5))
    idx_all, _ = ds.top_k(np.array([1.0, 0.0], dtype=np.float32), docs, k=10)
    assert len(idx_all) == 4


# --------------------------------------------------------------------------------------------
# Cache
# --------------------------------------------------------------------------------------------


class FakeEncoder(ds.Encoder):
    def __init__(self) -> None:
        self.spec = ds.MODELS["minilm"]
        self.max_len = 256
        self.device = "cpu"
        self.calls = 0

    def encode(self, texts, batch_size=32):  # type: ignore[override]
        self.calls += 1
        rng = np.random.default_rng(len(texts))
        return _unit(rng.normal(size=(len(texts), 4)))


def test_embed_cache_roundtrip_and_staleness(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(ds, "EMBEDDINGS_DIR", tmp_path)
    enc = FakeEncoder()
    texts, ids = ["a b", "c d", "e f"], ["valid-000000", "valid-000001", "valid-000002"]
    emb, meta = ds.embed_cached(enc, texts, ids, "valid", "code", "sha-x")
    assert not meta["from_cache"] and enc.calls == 1
    path = ds.cache_path(enc.spec, "valid", "code", 256)
    assert path.name == "minilm_1110a243_valid_code_len256.npy"
    emb2, meta2 = ds.embed_cached(enc, texts, ids, "valid", "code", "sha-x")
    assert meta2["from_cache"] and enc.calls == 1
    np.testing.assert_array_equal(emb, emb2)
    with pytest.raises(ValueError, match="stale"):  # data checksum changed
        ds.embed_cached(enc, texts, ids, "valid", "code", "sha-y")
    with pytest.raises(ValueError, match="stale"):  # row order changed
        ds.embed_cached(enc, texts, ids[::-1], "valid", "code", "sha-x")
    np.save(path, emb + 1, allow_pickle=False)  # tamper with the array
    with pytest.raises(ds.ChecksumError):
        ds.embed_cached(enc, texts, ids, "valid", "code", "sha-x")


def test_saved_embeddings_are_not_pickles(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(ds, "EMBEDDINGS_DIR", tmp_path)
    enc = FakeEncoder()
    ds.embed_cached(enc, ["x y"], ["valid-000000"], "valid", "query", "s")
    path = ds.cache_path(enc.spec, "valid", "query", 256)
    arr = np.load(path, allow_pickle=False)
    assert arr.dtype == np.float32 and arr.shape == (1, 4)


# --------------------------------------------------------------------------------------------
# Model specs and loading safeguards
# --------------------------------------------------------------------------------------------


@pytest.mark.parametrize("key", list(ds.MODELS))
def test_model_specs_are_pinned_and_safe(key: str) -> None:
    spec = ds.MODELS[key]
    assert re.fullmatch(r"[0-9a-f]{40}", spec.revision)
    assert re.fullmatch(r"[0-9a-f]{64}", spec.weights_sha256)
    assert spec.weights == "model.safetensors"
    forbidden = (".bin", ".h5", ".ot", ".py", ".msgpack", ".pkl", ".pt")
    assert not any(f.endswith(forbidden) for f in spec.files)
    assert spec.default_max_len <= spec.max_positions


def test_st_modules_allowlist(tmp_path) -> None:
    good = [{"type": "sentence_transformers.models.Transformer"},
            {"type": "sentence_transformers.models.Pooling"}]  # fmt: skip
    (tmp_path / "modules.json").write_text(json.dumps(good))
    assert ds.check_st_modules(tmp_path) == [g["type"] for g in good]
    (tmp_path / "modules.json").write_text(json.dumps([*good, {"type": "evil.module.Thing"}]))
    with pytest.raises(ValueError, match="refusing"):
        ds.check_st_modules(tmp_path)


def test_dense_experiments_refuse_test_split() -> None:
    from src.dense_experiments import main

    with pytest.raises(SystemExit, match="FINAL TEST RUN"):
        main(["--split", "test"])


# --------------------------------------------------------------------------------------------
# Real models (skipped when the pinned weights have not been downloaded)
# --------------------------------------------------------------------------------------------


def _have(key: str) -> bool:
    spec = ds.MODELS[key]
    return (spec.local_dir / spec.weights).exists()


@pytest.mark.skipif(not _have("unixcoder"), reason="UniXcoder weights not downloaded")
def test_unixcoder_reproduces_model_card_example() -> None:
    """The UniXcoder model card's zero-shot code-search example: cos 0.3002 and 0.1881."""
    enc = ds.load_encoder("unixcoder", 512, device="cpu")
    v = enc.encode(
        [
            "def f(a,b): if a>b: return a else return b",
            "def f(a,b): if a<b: return a else return b",
            "return maximum value",
        ]
    )
    assert float(v[0] @ v[2]) == pytest.approx(0.3002, abs=1e-4)
    assert float(v[1] @ v[2]) == pytest.approx(0.1881, abs=1e-4)
    ids = enc.input_ids("x " * 2000)
    assert len(ids) == 512 and ids[:3] == [0, enc.mode_id, 2] and ids[-1] == 2


@pytest.mark.skipif(not _have("minilm"), reason="MiniLM weights not downloaded")
def test_minilm_outputs_unit_vectors_and_respects_max_len() -> None:
    enc = ds.load_encoder("minilm", 256, device="cpu")
    v = enc.encode(["read a json file", "def f(): pass"])
    assert v.shape == (2, 384)
    np.testing.assert_allclose(np.linalg.norm(v, axis=1), 1.0, atol=1e-5)
    assert enc.model.max_seq_length == 256
    assert enc.token_lengths(["hello world"])[0] == 4  # [CLS] hello world [SEP]
