"""64-bit perceptual hashes. Each takes a 2-D uint8 image and returns a Python int."""
import cv2
import numpy as np


def _pack(bits):
    return int.from_bytes(np.packbits(bits.ravel()).tobytes(), "big")


def ahash(gray):
    small = cv2.resize(gray, (8, 8), interpolation=cv2.INTER_AREA)
    return _pack(small > small.mean())


def dhash(gray):
    small = cv2.resize(gray, (9, 8), interpolation=cv2.INTER_AREA)
    return _pack(small[:, 1:] > small[:, :-1])


def phash(gray):
    small = cv2.resize(gray, (32, 32), interpolation=cv2.INTER_AREA).astype(np.float32)
    low = cv2.dct(small)[:8, :8]
    return _pack(low > np.median(low))


HASHES = {"ahash": ahash, "dhash": dhash, "phash": phash}
