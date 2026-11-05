"""Download the CodeSearchNet Python valid/test files from the Hugging Face Hub, pinned to a commit.

Records the SHA-256 of every file in data/MANIFEST.json and verifies it on load. Archives are
extracted only under data/raw/, rejecting absolute paths and ".." members. No remote code is run.
"""
