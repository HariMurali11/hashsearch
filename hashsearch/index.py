"""Find every stored 64-bit hash within Hamming distance r of a query."""
from collections import defaultdict
from itertools import combinations

import numpy as np

BANDS, WIDTH = 4, 16


class BruteForce:
    def __init__(self, codes):
        self.codes = np.asarray(codes, dtype=np.uint64)

    def search(self, query, radius):
        distance = np.bitwise_count(self.codes ^ np.uint64(query))
        return np.flatnonzero(distance <= radius).tolist()


class MultiIndex:
    """Multi-index hashing (Norouzi et al.). Exact, not approximate.

    Split each code into 4 bands of 16 bits. If two codes differ in at most r bits,
    at least one band differs in at most r // 4 bits (pigeonhole). So only codes that
    nearly match some band need a full comparison.
    """

    def __init__(self, codes):
        self.codes = [int(c) for c in codes]
        self.tables = [defaultdict(list) for _ in range(BANDS)]
        for item, code in enumerate(self.codes):
            for band, table in enumerate(self.tables):
                table[(code >> (band * WIDTH)) & 0xFFFF].append(item)
        self._masks = {}

    def _flips(self, distance):
        if distance not in self._masks:
            self._masks[distance] = [
                sum(1 << b for b in bits)
                for d in range(distance + 1)
                for bits in combinations(range(WIDTH), d)
            ]
        return self._masks[distance]

    def search(self, query, radius):
        if radius < 0:
            return []
        query = int(query)
        candidates = set()
        flips = self._flips(min(radius // BANDS, WIDTH))
        for band, table in enumerate(self.tables):
            key = (query >> (band * WIDTH)) & 0xFFFF
            for mask in flips:
                candidates.update(table.get(key ^ mask, ()))
        return sorted(i for i in candidates if (self.codes[i] ^ query).bit_count() <= radius)
