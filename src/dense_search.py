"""Dense retrieval with frozen pretrained encoders (CLAUDE.md §3 rule 8, §4, §5).

- Models are pinned to a commit (:data:`MODELS`) and downloaded file by file over HTTPS into
  ``data/models/<org>__<name>/<revision>/``. Only an allowlist of config/tokenizer files and
  ``model.safetensors`` is fetched (never ``.bin``/``.h5``/scripts); each file's SHA-256 is
  recorded in ``data/MANIFEST.json`` and verified before loading. ``trust_remote_code`` is never
  passed (its default, False, is kept).
- all-MiniLM-L6-v2 is loaded with sentence-transformers (its own Transformer -> mean Pooling ->
  Normalize pipeline, read from ``modules.json`` after an allowlist check).
- UniXcoder is loaded with plain ``transformers`` (``RobertaModel``) and encoded as in the
  official zero-shot code-search usage, microsoft/CodeBERT @ c0de43d3 (MIT):
  ``UniXcoder/unixcoder.py`` (``tokenize(mode="<encoder-only>")`` and ``forward``) and
  ``UniXcoder/downstream-tasks/code-search/model.py``: input ``[CLS] <encoder-only> [SEP]
  tokens[:L-4] [SEP]``, attention mask = non-padding tokens, mean pooling over non-padding
  tokens, then L2 normalization. https://github.com/microsoft/CodeBERT/tree/c0de43d3aaf38e89290f1efb771f8de845e7a489/UniXcoder
- Embeddings are float32, L2-normalized and cached as ``data/embeddings/<model>_<rev>_<split>_
  <kind>_len<L>.npy`` (loaded with ``allow_pickle=False``) plus a JSON sidecar with checksums.
- Search is exact brute force: cosine = dot product, computed in query chunks.
"""

from __future__ import annotations

import hashlib
import json
import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np

from src.download_data import (
    DATA_DIR,
    ChecksumError,
    manifest_key,
    read_manifest,
    sha256_file,
    verify_file,
    write_manifest,
)
from src.evaluate import ranks_of_correct_batch

MODELS_DIR = DATA_DIR / "models"
EMBEDDINGS_DIR = DATA_DIR / "embeddings"
CHUNK_SIZE = 1000

Backend = Literal["sentence-transformers", "unixcoder", "marian"]  # marian: src/translate.py

# sentence-transformers module classes we accept in modules.json (anything else is refused).
ALLOWED_ST_MODULES = {
    "sentence_transformers.models.Transformer",
    "sentence_transformers.models.Pooling",
    "sentence_transformers.models.Normalize",
}


@dataclass(frozen=True)
class ModelSpec:
    """A pinned pretrained encoder and the exact files we download for it."""

    key: str  # short name used in file names and results
    repo_id: str
    revision: str  # full commit hash
    backend: Backend
    files: tuple[str, ...]  # config/tokenizer files (small, non-executable)
    weights: str  # always "model.safetensors"
    weights_sha256: str  # Hub LFS SHA-256 of the weights at `revision`
    max_positions: int  # longest input (tokens incl. special tokens) the model can take
    default_max_len: int  # max_seq_length / max_length the model card or official code uses

    @property
    def local_dir(self) -> Path:
        return MODELS_DIR / self.repo_id.replace("/", "__") / self.revision

    @property
    def short_rev(self) -> str:
        return self.revision[:8]


_ST_FILES = (
    "README.md",
    "config.json",
    "config_sentence_transformers.json",
    "modules.json",
    "sentence_bert_config.json",
    "1_Pooling/config.json",
    "special_tokens_map.json",
    "tokenizer.json",
    "tokenizer_config.json",
)

MODELS: dict[str, ModelSpec] = {
    # main @ 2026-06-01; ships model.safetensors on main.
    "minilm": ModelSpec(
        key="minilm",
        repo_id="sentence-transformers/all-MiniLM-L6-v2",
        revision="1110a243fdf4706b3f48f1d95db1a4f5529b4d41",
        backend="sentence-transformers",
        files=(*_ST_FILES, "vocab.txt"),
        weights="model.safetensors",
        weights_sha256="53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db",
        max_positions=512,
        default_max_len=256,
    ),
    # main (5604afdc, 2024-07-31) has only pytorch_model.bin. refs/pr/8 = SFconvertbot's
    # "Adding `safetensors` variant of this model" (2024-10-22), whose parent is 5604afdc and
    # which only adds model.safetensors (+ .gitattributes). CLAUDE.md §5 rule 4.
    "unixcoder": ModelSpec(
        key="unixcoder",
        repo_id="microsoft/unixcoder-base",
        revision="558aa506226b13a7e83f66cb38c53e61b9603eac",
        backend="unixcoder",
        files=(
            "README.md",
            "config.json",
            "merges.txt",
            "special_tokens_map.json",
            "tokenizer_config.json",
            "vocab.json",
        ),
        weights="model.safetensors",
        weights_sha256="b5a4aa079e24e6f520fa8bc4ba436ebc3266fdbf9c88607f6b0ad95f6e243b2c",
        max_positions=1024,  # 1026 position embeddings - RoBERTa padding offset 2
        default_max_len=512,  # unixcoder.py tokenize() default (code-search fine-tuning: 256)
    ),
    # Optional Phase 8 (Turkish queries); pinned now, not evaluated in Phase 5.
    "multilingual-minilm": ModelSpec(
        key="multilingual-minilm",
        repo_id="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        revision="e8f8c211226b894fcb81acc59f3b34ba3efd5f42",
        backend="sentence-transformers",
        files=_ST_FILES,
        weights="model.safetensors",
        weights_sha256="eaa086f0ffee582aeb45b36e34cdd1fe2d6de2bef61f8a559a1bbc9bd955917b",
        max_positions=512,
        default_max_len=128,
    ),
}


# --------------------------------------------------------------------------------------------
# Pinned download + verification
# --------------------------------------------------------------------------------------------


def download_model(spec: ModelSpec, include_weights: bool = True) -> Path:
    """Download the allowlisted files of a pinned model, check and record their SHA-256.

    Weights are checked against the pinned Hub LFS hash. Small files are recorded on first
    download; a later download with a different hash raises :class:`ChecksumError`.
    """
    from huggingface_hub import hf_hub_download  # lazy: only needed when downloading

    names = [*spec.files, *([spec.weights] if include_weights else [])]
    manifest = read_manifest()
    for name in names:
        local = Path(
            hf_hub_download(
                repo_id=spec.repo_id,
                filename=name,
                revision=spec.revision,
                local_dir=spec.local_dir,
            )
        )
        digest = sha256_file(local)
        if name == spec.weights and digest != spec.weights_sha256:
            raise ChecksumError(f"{spec.key} weights: got {digest}, pinned {spec.weights_sha256}")
        key = manifest_key(local)
        old = manifest["files"].get(key)
        if old is not None and old["sha256"] != digest:
            raise ChecksumError(f"{key} changed since it was recorded")
        manifest["files"][key] = {
            "sha256": digest,
            "bytes": local.stat().st_size,
            "source": f"https://huggingface.co/{spec.repo_id}/resolve/{spec.revision}/{name}",
            "repo_id": spec.repo_id,
            "revision": spec.revision,
        }
    write_manifest(manifest)
    return spec.local_dir


def verify_model_files(spec: ModelSpec) -> Path:
    """Verify every allowlisted file (and the weights) against the manifest; refuse extras."""
    root = spec.local_dir
    for name in (*spec.files, spec.weights):
        verify_file(root / name)
    for bad in ("pytorch_model.bin", "tf_model.h5", "rust_model.ot", "flax_model.msgpack"):
        if (root / bad).exists():
            raise ChecksumError(f"unexpected non-safetensors weights in {root}: {bad}")
    if not list(root.glob("*.safetensors")):
        raise ChecksumError(f"no safetensors weights in {root}")
    return root


def check_st_modules(model_dir: Path) -> list[str]:
    """Return the module types in modules.json; raise if any is outside the allowlist."""
    modules = json.loads((model_dir / "modules.json").read_text(encoding="utf-8"))
    types = [m["type"] for m in modules]
    bad = [t for t in types if t not in ALLOWED_ST_MODULES]
    if bad:
        raise ValueError(f"refusing sentence-transformers modules {bad}")
    return types


def pick_device() -> str:
    """torch MPS if available, else CPU (CLAUDE.md §6)."""
    import torch

    return "mps" if torch.backends.mps.is_available() else "cpu"


# --------------------------------------------------------------------------------------------
# Encoders
# --------------------------------------------------------------------------------------------


class Encoder:
    """Common interface: ``encode(texts) -> float32 (n, dim)``, L2-normalized rows."""

    spec: ModelSpec
    max_len: int
    device: str

    def encode(self, texts: Sequence[str], batch_size: int = 32) -> np.ndarray:
        raise NotImplementedError

    def token_lengths(self, texts: Sequence[str]) -> np.ndarray:
        """Untruncated input length in tokens, including the special tokens the model adds."""
        raise NotImplementedError


class SentenceTransformerEncoder(Encoder):
    """sentence-transformers model (Transformer -> Pooling -> Normalize) from a verified dir."""

    def __init__(self, spec: ModelSpec, max_len: int, device: str | None = None) -> None:
        from sentence_transformers import SentenceTransformer

        if max_len > spec.max_positions:
            raise ValueError(f"{spec.key}: max_len {max_len} > {spec.max_positions}")
        root = verify_model_files(spec)
        self.module_types = check_st_modules(root)
        self.spec, self.max_len, self.device = spec, max_len, device or pick_device()
        self.model = SentenceTransformer(
            str(root),
            device=self.device,
            local_files_only=True,
            model_kwargs={"use_safetensors": True},
        )
        self.model.max_seq_length = max_len
        self.model.eval()

    def encode(self, texts: Sequence[str], batch_size: int = 32) -> np.ndarray:
        emb = self.model.encode(
            list(texts),
            batch_size=batch_size,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return np.ascontiguousarray(emb, dtype=np.float32)

    def token_lengths(self, texts: Sequence[str]) -> np.ndarray:
        tok = self.model.tokenizer
        return np.array([len(tok(t, add_special_tokens=True)["input_ids"]) for t in texts])


class UniXcoderEncoder(Encoder):
    """UniXcoder in encoder-only mode with mean pooling (official code-search usage, see module
    docstring). Inputs are sorted by length and padded per batch; results are returned in the
    original order."""

    MODE_TOKEN = "<encoder-only>"
    N_SPECIAL = 4  # [CLS] <encoder-only> [SEP] ... [SEP]

    def __init__(self, spec: ModelSpec, max_len: int, device: str | None = None) -> None:
        import torch
        from transformers import RobertaModel, RobertaTokenizer

        if max_len > spec.max_positions or max_len <= self.N_SPECIAL:
            raise ValueError(f"{spec.key}: invalid max_len {max_len}")
        root = verify_model_files(spec)
        self.spec, self.max_len, self.device = spec, max_len, device or pick_device()
        self.tokenizer = RobertaTokenizer.from_pretrained(str(root), local_files_only=True)
        self.model = RobertaModel.from_pretrained(
            str(root), local_files_only=True, use_safetensors=True, add_pooling_layer=False
        ).to(self.device)
        self.model.eval()
        self.pad_id = self.model.config.pad_token_id
        self.mode_id = self.tokenizer.convert_tokens_to_ids(self.MODE_TOKEN)
        if self.mode_id == self.tokenizer.unk_token_id:
            raise ValueError("tokenizer has no <encoder-only> token")
        self._torch = torch

    def input_ids(self, text: str) -> list[int]:
        """Official ``tokenize(mode="<encoder-only>")``: truncate to L-4 tokens, add specials."""
        tok = self.tokenizer
        tokens = tok.tokenize(text)[: self.max_len - self.N_SPECIAL]
        tokens = [tok.cls_token, self.MODE_TOKEN, tok.sep_token, *tokens, tok.sep_token]
        return tok.convert_tokens_to_ids(tokens)

    def token_lengths(self, texts: Sequence[str]) -> np.ndarray:
        return np.array([len(self.tokenizer.tokenize(t)) + self.N_SPECIAL for t in texts])

    def encode(self, texts: Sequence[str], batch_size: int = 32) -> np.ndarray:
        torch = self._torch
        ids = [self.input_ids(t) for t in texts]
        order = np.argsort([-len(x) for x in ids], kind="stable")
        out = np.empty((len(ids), self.model.config.hidden_size), dtype=np.float32)
        with torch.inference_mode():
            for start in range(0, len(ids), batch_size):
                idx = order[start : start + batch_size]
                width = max(len(ids[i]) for i in idx)
                batch = torch.full((len(idx), width), self.pad_id, dtype=torch.long)
                for row, i in enumerate(idx):
                    batch[row, : len(ids[i])] = torch.tensor(ids[i])
                batch = batch.to(self.device)
                mask = batch.ne(self.pad_id)
                hidden = self.model(batch, attention_mask=mask.long())[0]
                m = mask.unsqueeze(-1).to(hidden.dtype)
                pooled = (hidden * m).sum(1) / m.sum(1)
                pooled = torch.nn.functional.normalize(pooled, p=2, dim=1)
                out[idx] = pooled.float().cpu().numpy()
        return out


def load_encoder(key: str, max_len: int, device: str | None = None) -> Encoder:
    """Build the encoder for ``MODELS[key]`` from its verified local files."""
    spec = MODELS[key]
    if spec.backend == "sentence-transformers":
        return SentenceTransformerEncoder(spec, max_len, device)
    return UniXcoderEncoder(spec, max_len, device)


# --------------------------------------------------------------------------------------------
# Embedding cache
# --------------------------------------------------------------------------------------------


def ids_sha256(ids: Sequence[str]) -> str:
    """SHA-256 of the newline-joined ids (identifies which rows, in which order, were embedded)."""
    return hashlib.sha256("\n".join(ids).encode("utf-8")).hexdigest()


def cache_path(spec: ModelSpec, split: str, kind: str, max_len: int) -> Path:
    """``data/embeddings/<model>_<rev8>_<split>_<kind>_len<L>.npy``."""
    return EMBEDDINGS_DIR / f"{spec.key}_{spec.short_rev}_{split}_{kind}_len{max_len}.npy"


def embed_cached(
    encoder: Encoder,
    texts: Sequence[str],
    ids: Sequence[str],
    split: str,
    kind: str,
    data_sha256: str,
    batch_size: int = 32,
    progress: Callable[[str], None] | None = None,
) -> tuple[np.ndarray, dict]:
    """Return embeddings for ``texts`` from the cache, or compute and cache them.

    The sidecar JSON records model, revision, split, kind, max_len, data checksum, ids checksum,
    the .npy checksum and the original embedding time. A cache whose sidecar does not match is
    an error (delete the stale files by hand), never silently reused.
    """
    spec = encoder.spec
    path = cache_path(spec, split, kind, encoder.max_len)
    meta_path = path.with_suffix(".json")
    expect = {
        "model": spec.repo_id,
        "revision": spec.revision,
        "split": split,
        "kind": kind,
        "max_len": encoder.max_len,
        "n": len(texts),
        "data_sha256": data_sha256,
        "ids_sha256": ids_sha256(ids),
    }
    if path.exists() and meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if any(meta.get(k) != v for k, v in expect.items()):
            raise ValueError(f"stale embedding cache {path.name}: sidecar does not match")
        if sha256_file(path) != meta["npy_sha256"]:
            raise ChecksumError(f"{path.name} does not match its sidecar checksum")
        emb = np.load(path, allow_pickle=False)
        return emb, {**meta, "from_cache": True}
    if progress:
        progress(f"embedding {len(texts):,} {kind} texts with {spec.key} (len {encoder.max_len})")
    t0 = time.perf_counter()
    emb = encoder.encode(texts, batch_size=batch_size)
    seconds = time.perf_counter() - t0
    if emb.shape[0] != len(texts) or not np.isfinite(emb).all():
        raise ValueError("bad embeddings (wrong shape or non-finite values)")
    path.parent.mkdir(parents=True, exist_ok=True)
    np.save(path, emb, allow_pickle=False)
    meta = {
        **expect,
        "dim": int(emb.shape[1]),
        "dtype": str(emb.dtype),
        "device": encoder.device,
        "batch_size": batch_size,
        "embed_seconds": seconds,
        "npy_sha256": sha256_file(path),
    }
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return emb, {**meta, "from_cache": False}


# --------------------------------------------------------------------------------------------
# Search
# --------------------------------------------------------------------------------------------


def check_normalized(x: np.ndarray, atol: float = 1e-3) -> None:
    """Raise if any row of ``x`` is not unit length (cosine = dot product requires it)."""
    norms = np.linalg.norm(x, axis=1)
    if not np.allclose(norms, 1.0, atol=atol):
        raise ValueError(f"rows not L2-normalized (norms {norms.min():.4f}..{norms.max():.4f})")


def dense_ranks_of_correct(
    queries: np.ndarray,
    docs: np.ndarray,
    correct_idx: np.ndarray,
    chunk_size: int = CHUNK_SIZE,
) -> np.ndarray:
    """Pessimistic 1-based rank of each query's correct document (exact brute force).

    Scores are dot products of L2-normalized vectors (= cosine), computed for ``chunk_size``
    queries at a time so that at most ``chunk_size x n_docs`` scores are in memory.
    """
    check_normalized(queries)
    check_normalized(docs)
    correct_idx = np.asarray(correct_idx, dtype=np.int64)
    if correct_idx.shape != (queries.shape[0],):
        raise ValueError("one correct index per query is required")
    ranks = np.empty(queries.shape[0], dtype=np.int64)
    for s in range(0, queries.shape[0], chunk_size):
        scores = queries[s : s + chunk_size] @ docs.T
        ranks[s : s + chunk_size] = ranks_of_correct_batch(scores, correct_idx[s : s + chunk_size])
    return ranks


def top_k(query: np.ndarray, docs: np.ndarray, k: int = 10) -> tuple[np.ndarray, np.ndarray]:
    """Top-k documents for one query vector: (indices, scores), best first.

    Ties are broken by lower document index (stable order on the sorted candidates).
    """
    scores = docs @ query
    k = min(k, scores.shape[0])
    cand = np.argpartition(-scores, k - 1)[:k]
    cand = cand[np.lexsort((cand, -scores[cand]))]
    return cand, scores[cand]
