"""Transparent BM25 implementation with numpy/scipy.sparse, cross-checked against `bm25s`.

Every result states its IDF variant and k1/b. Textbook reference: IDF = ln((N - n + 0.5)/(n + 0.5)),
k1 = 1.2, b = 0.75.
"""
