"""Local Turkish → English machine translation with a pinned MarianMT model (Phase 12).

Model: Helsinki-NLP/opus-mt-tr-en (Apache-2.0) at revision :data:`TRANSLATOR` ``a01ed04b``
= ``refs/pr/3``, SFconvertbot's "Adding `safetensors` variant of this model" (2023-08-22). Its
parent is main ``19c65427``; it only adds ``model.safetensors`` (+ ``.gitattributes``), and every
other file has the same git blob id as on main. Main has only pickle ``pytorch_model.bin`` /
``tf_model.h5``. The converted tensors were checked byte-for-byte against the storages of main's
``pytorch_model.bin`` without unpickling it (docs/model_notes.md), so outputs are identical.

Download and loading follow CLAUDE.md §5: allowlisted files only, SHA-256 recorded in
data/MANIFEST.json and verified before loading, safetensors only, no ``trust_remote_code``.

Decoding (pre-registered, docs/translate_then_search.md): greedy (``num_beams=1``,
``do_sample=False``), ``max_new_tokens=128``, one sentence per call (no padding), CPU. Every other
generation setting comes from the pinned ``generation_config.json``. The input text is passed
unchanged: no preprocessing and no protection of code terms.
"""

from __future__ import annotations

from collections.abc import Sequence

from src.dense_search import ModelSpec, download_model, verify_model_files

TRANSLATOR = ModelSpec(
    key="opus-mt-tr-en",
    repo_id="Helsinki-NLP/opus-mt-tr-en",
    revision="a01ed04b0bd6624fb4f699e3a8d8880a7004e00f",
    backend="marian",
    files=(
        "README.md",
        "config.json",
        "generation_config.json",
        "source.spm",
        "target.spm",
        "tokenizer_config.json",
        "vocab.json",
    ),
    weights="model.safetensors",
    weights_sha256="3f0a37b902b2930522295359dda8336387d2cc2d6afbb9b117dd2c8b702da3d9",
    max_positions=512,
    default_max_len=512,
)

# Pre-registered decoding settings (never changed after the protocol commit).
DECODING: dict[str, object] = {"num_beams": 1, "do_sample": False, "max_new_tokens": 128}
DEVICE = "cpu"


def download_translator() -> None:
    """Fetch the pinned allowlisted files (records/verifies SHA-256 in data/MANIFEST.json)."""
    download_model(TRANSLATOR)


class Translator:
    """Pinned opus-mt-tr-en with the pre-registered deterministic decoding."""

    def __init__(self, device: str = DEVICE) -> None:
        import torch
        from transformers import MarianMTModel, MarianTokenizer

        root = verify_model_files(TRANSLATOR)
        self.device = device
        self.tokenizer = MarianTokenizer.from_pretrained(str(root), local_files_only=True)
        self.model = MarianMTModel.from_pretrained(
            str(root), local_files_only=True, use_safetensors=True
        ).to(device)
        self.model.eval()
        self._torch = torch

    def translate_one(self, text: str) -> str:
        """Translate one text with :data:`DECODING`; the input is used exactly as given."""
        enc = self.tokenizer([text], return_tensors="pt").to(self.device)
        with self._torch.inference_mode():
            out = self.model.generate(**enc, **DECODING)
        return self.tokenizer.decode(out[0], skip_special_tokens=True)

    def translate(self, texts: Sequence[str]) -> list[str]:
        """One call per text (batch size 1, so no padding can change any output)."""
        return [self.translate_one(t) for t in texts]

    def input_lengths(self, texts: Sequence[str]) -> list[int]:
        """Source length in tokens, including ``</s>`` (checks that nothing is truncated)."""
        return [len(self.tokenizer(t)["input_ids"]) for t in texts]


if __name__ == "__main__":
    download_translator()
    print(f"downloaded and verified {TRANSLATOR.repo_id} @ {TRANSLATOR.short_rev}")
