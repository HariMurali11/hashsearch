"""1) Which hash survives which edit? 2) When is the index faster than brute force?"""
import random
import time
from pathlib import Path

import cv2
import numpy as np
from skimage import data

from hashsearch import HASHES, BruteForce, MultiIndex

OUT = Path(__file__).parent.parent / "results"
IMAGES = ["camera", "coins", "brick", "grass", "gravel", "moon", "coffee", "chelsea",
          "rocket", "astronaut", "hubble_deep_field", "retina", "immunohistochemistry"]
TILE = 128


def tiles():
    for name in IMAGES:
        image = getattr(data, name)()
        if image.ndim == 3:
            image = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        for y in range(0, image.shape[0] - TILE + 1, TILE):
            for x in range(0, image.shape[1] - TILE + 1, TILE):
                tile = image[y:y + TILE, x:x + TILE]
                if tile.std() > 10:  # flat tiles have no content to identify
                    yield tile


def warp(image, angle):
    matrix = cv2.getRotationMatrix2D((TILE / 2, TILE / 2), angle, 1)
    return cv2.warpAffine(image, matrix, (TILE, TILE), borderMode=cv2.BORDER_REFLECT)


RNG = np.random.default_rng(0)
EDITS = {
    "JPEG q30": lambda t: cv2.imdecode(cv2.imencode(".jpg", t, [1, 30])[1], 0),
    "half size": lambda t: cv2.resize(t, (TILE // 2, TILE // 2), interpolation=cv2.INTER_AREA),
    "brighter": lambda t: cv2.add(t, 30),
    "noise": lambda t: np.clip(t + RNG.normal(0, 8, t.shape), 0, 255).astype(np.uint8),
    "crop 5%": lambda t: t[3:-3, 3:-3],
    "rotate 5 deg": lambda t: warp(t, 5),
}


def robustness():
    originals = list(tiles())
    rows = {}
    for name, fn in HASHES.items():
        codes = [fn(t) for t in originals]
        different = [(a ^ b).bit_count() for i, a in enumerate(codes) for b in codes[i + 1:]]
        # largest radius that wrongly matches at most 0.1% of unrelated pairs
        radius = max(r for r in range(-1, 65)
                     if np.mean(np.array(different) <= r) <= 0.001)
        recall = {edit: np.mean([(fn(change(t)) ^ c).bit_count() <= radius
                                 for t, c in zip(originals, codes, strict=True)])
                  for edit, change in EDITS.items()}
        rows[name] = (radius, recall)
    lines = [f"{len(originals)} tiles. Radius chosen so at most 0.1% of unrelated pairs match.",
             "", "| hash | radius | " + " | ".join(EDITS) + " |",
             "|---" * (len(EDITS) + 2) + "|"]
    for name, (radius, recall) in rows.items():
        lines.append(f"| {name} | {radius} | " + " | ".join(f"{v:.0%}" for v in recall.values())
                     + " |")
    return lines


def timing():
    rng = random.Random(0)
    lines = ["Uniform random codes, median of 3 passes over 100 queries. Times in ms per query.",
             "", "| codes | radius | brute force | multi-index |", "|---|---|---|---|"]
    for size in (10_000, 100_000, 1_000_000):
        codes = [rng.getrandbits(64) for _ in range(size)]
        indexes = BruteForce(codes), MultiIndex(codes)
        for radius in (3, 7, 11, 15):
            queries = [codes[rng.randrange(size)] ^ (1 << rng.randrange(64)) for _ in range(100)]
            times = []
            for index in indexes:
                passes = []
                index.search(queries[0], radius)  # build lazy masks outside the timing
                for _ in range(3):
                    start = time.perf_counter()
                    for q in queries:
                        index.search(q, radius)
                    passes.append((time.perf_counter() - start) * 10)
                times.append(sorted(passes)[1])
            lines.append(f"| {size:,} | {radius} | {times[0]:.3f} | {times[1]:.3f} |")
    return lines


def main():
    OUT.mkdir(exist_ok=True)
    text = "\n".join(["### Robustness", "", *robustness(), "", "### Search speed", "",
                      *timing()]) + "\n"
    (OUT / "benchmark.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
