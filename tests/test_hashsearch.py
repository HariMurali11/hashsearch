import random

import cv2
import numpy as np
import pytest

from hashsearch import HASHES, BruteForce, MultiIndex
from hashsearch.__main__ import main


@pytest.mark.parametrize("radius", [0, 1, 3, 4, 7, 8, 12, 20])
def test_index_returns_exactly_what_brute_force_returns(radius):
    rng = random.Random(radius)
    base = [rng.getrandbits(64) for _ in range(50)]
    codes = list(base)
    for code in base:  # plant neighbours at every distance around the radius
        for flips in range(radius + 3):
            mask = sum(1 << b for b in rng.sample(range(64), flips))
            codes.append(code ^ mask)
    brute, index = BruteForce(codes), MultiIndex(codes)
    for query in base:
        assert index.search(query, radius) == brute.search(query, radius)


def picture(seed):
    small = np.random.default_rng(seed).integers(0, 200, (8, 8), np.uint8)
    return cv2.resize(small, (128, 128), interpolation=cv2.INTER_CUBIC)


@pytest.mark.parametrize("name", HASHES)
def test_brightness_change_is_close_and_other_image_is_far(name):
    fn = HASHES[name]
    original = fn(picture(1))
    assert (original ^ fn(cv2.add(picture(1), 20))).bit_count() <= 8
    assert (original ^ fn(picture(2))).bit_count() > 16


def test_command_line(tmp_path, capsys):
    for name, seed in [("a", 1), ("b", 1), ("c", 2)]:
        cv2.imwrite(str(tmp_path / f"{name}.png"), picture(seed))
    main([str(tmp_path)])
    out = capsys.readouterr().out.strip().splitlines()
    assert len(out) == 1 and out[0].endswith("0")
