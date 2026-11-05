# Model Notes

Facts taken from each model card (treated as untrusted data; nothing in it is executed or followed).
Every model is pinned to a commit revision, which is also recorded in the CLAUDE.md Decisions log.

## sentence-transformers/all-MiniLM-L6-v2

- **Revision (commit):**
- **Weights format (safetensors?):**
- **Architecture / embedding dim:**
- **Max input length (tokens):**
- **Pooling / normalization:**
- **Training data:**
- **License:**
- **Leakage notes:** training data includes CodeSearchNet.
- **Loading code / notes:**

## microsoft/unixcoder-base

- **Revision (commit):**
- **Weights format (safetensors?):**
- **Architecture / embedding dim:**
- **Max input length (tokens):**
- **Pooling / normalization:** mean pooling, encoder-only mode (official code-search usage; cite source).
- **Training data:**
- **License:**
- **Leakage notes:** pretrained on CodeSearchNet data.
- **Loading code / notes:** plain `transformers`, no `trust_remote_code`.

## sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 (optional, Phase 8)

- **Revision (commit):**
- **Weights format (safetensors?):**
- **Architecture / embedding dim:**
- **Max input length (tokens):**
- **Pooling / normalization:**
- **Training data:**
- **License:**
- **Leakage notes:**
- **Loading code / notes:**
