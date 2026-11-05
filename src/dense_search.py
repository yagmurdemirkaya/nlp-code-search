"""Dense retrieval with frozen pretrained encoders.

Embeds queries and code (all-MiniLM-L6-v2 via sentence-transformers; UniXcoder via plain
transformers with mean pooling), L2-normalizes, caches embeddings as .npy in data/embeddings/,
and runs exact brute-force dot-product search in query chunks.
"""
