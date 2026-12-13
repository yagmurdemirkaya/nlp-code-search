"""Phase 12 translation wrapper: pinned spec, pre-registered decoding, determinism."""

from __future__ import annotations

import re

import pytest

import src.translate as tl

FORBIDDEN = (".bin", ".h5", ".ot", ".py", ".msgpack", ".pkl", ".pt")


def test_translator_spec_is_pinned_and_safe() -> None:
    spec = tl.TRANSLATOR
    assert spec.repo_id == "Helsinki-NLP/opus-mt-tr-en"
    assert spec.revision == "a01ed04b0bd6624fb4f699e3a8d8880a7004e00f"
    assert re.fullmatch(r"[0-9a-f]{64}", spec.weights_sha256)
    assert spec.weights == "model.safetensors"
    assert not any(f.endswith(FORBIDDEN) for f in spec.files)
    assert {"source.spm", "target.spm", "vocab.json", "generation_config.json"} <= set(spec.files)


def test_decoding_settings_are_the_preregistered_ones() -> None:
    assert tl.DECODING == {"num_beams": 1, "do_sample": False, "max_new_tokens": 128}
    assert tl.DEVICE == "cpu"


class _FakeBatch(dict):
    def to(self, device: str) -> _FakeBatch:
        self["device"] = device
        return self


class _FakeTokenizer:
    def __init__(self) -> None:
        self.calls: list[list[str]] = []

    def __call__(self, texts, return_tensors=None):
        texts = texts if isinstance(texts, list) else [texts]
        self.calls.append(texts)
        return _FakeBatch(input_ids=[[1, 2, 0]])

    def decode(self, ids, skip_special_tokens=False):
        assert skip_special_tokens
        return "translated"


class _FakeModel:
    def __init__(self) -> None:
        self.kwargs: list[dict] = []

    def generate(self, **kwargs):
        self.kwargs.append(kwargs)
        return [[5, 6, 0]]


def test_wrapper_applies_settings_and_passes_text_unchanged() -> None:
    import torch

    t = object.__new__(tl.Translator)
    t.tokenizer, t.model, t.device, t._torch = _FakeTokenizer(), _FakeModel(), "cpu", torch
    text = "  JSON'u   oku, dict'e çevir  "
    assert t.translate([text, "x"]) == ["translated", "translated"]
    assert t.tokenizer.calls == [[text], ["x"]]  # one text per call, unchanged
    for kw in t.model.kwargs:
        assert {k: kw[k] for k in tl.DECODING} == tl.DECODING
        assert kw["device"] == "cpu"


_HAVE = (tl.TRANSLATOR.local_dir / tl.TRANSLATOR.weights).exists()


@pytest.mark.skipif(not _HAVE, reason="opus-mt-tr-en weights not downloaded")
def test_real_translator_is_deterministic_on_fixed_sentences() -> None:
    """Fixed outputs recorded on 2026-12-13 (CPU, transformers 5.22.1, sentencepiece 0.2.3)."""
    t = tl.Translator()
    src = ["Bugün hava çok güzel.", "Bir dosyayı okuyup satırlarını listeye çevir.",
           "Kullanıcı adını ve şifresini kontrol et."]  # fmt: skip
    want = ["It's a beautiful day today.", "Read a file and translate your lines into a list.",
            "Check the user name and password."]  # fmt: skip
    assert t.translate(src) == want
    assert t.translate(src) == want
    assert t.model.generation_config.num_beams == 6  # pinned file; overridden per call
    assert max(t.input_lengths(src)) < tl.TRANSLATOR.max_positions
