import argparse
from pathlib import Path

import cv2

from .hashes import HASHES
from .index import MultiIndex


def main(argv=None):
    p = argparse.ArgumentParser(prog="hashsearch", description="List near-duplicate images.")
    p.add_argument("folder")
    p.add_argument("--hash", choices=sorted(HASHES), default="phash")
    p.add_argument("--radius", type=int, default=10)
    a = p.parse_args(argv)
    names, codes = [], []
    for path in sorted(Path(a.folder).rglob("*")):
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".bmp"}:
            image = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
            if image is not None:
                names.append(path)
                codes.append(HASHES[a.hash](image))
    index = MultiIndex(codes)
    for i, code in enumerate(codes):
        for j in index.search(code, a.radius):
            if j > i:
                print(f"{names[i]}\t{names[j]}\t{(code ^ codes[j]).bit_count()}")


if __name__ == "__main__":
    main()
