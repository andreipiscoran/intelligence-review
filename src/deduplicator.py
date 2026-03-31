"""
Deduplicator module for deduplicating text items using cosine similarity
and the Union-Find algorithm.
"""

import numpy as np

SIMILARITY_THRESHOLD = 0.8


class _UnionFind:
    def __init__(self, n: int):
        self.parent = list(range(n))

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, x: int, y: int) -> None:
        px, py = self.find(x), self.find(y)
        if px != py:
            self.parent[py] = px


def deduplicate(items: list[str], embeddings: np.ndarray, threshold: float = SIMILARITY_THRESHOLD) -> list[dict]:
    if not items:
        return []

    n = len(items)
    sim = np.dot(embeddings, embeddings.T)
    uf = _UnionFind(n)

    for i in range(n):
        for j in range(i + 1, n):
            if sim[i][j] > threshold:
                uf.union(i, j)

    groups: dict[int, list[int]] = {}
    for i in range(n):
        groups.setdefault(uf.find(i), []).append(i)

    return [{"item": items[g[0]], "count": len(g)} for g in (groups[r] for r in sorted(groups))]
