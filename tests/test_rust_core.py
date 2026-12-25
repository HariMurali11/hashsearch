from pathlib import Path

from hashsearch._core import RustHammingIndex


def test_rust_index_query_and_batch() -> None:
    codes = [0b0000, 0b0001, 0b0011, 0b1111]
    idx = RustHammingIndex(codes)
    assert len(idx) == 4

    hits = idx.query(0b0000, 1)
    assert hits == [(0, 0), (1, 1)]

    batch = idx.query_batch([0b0000, 0b1111], 1)
    assert batch[0] == [(0, 0), (1, 1)]
    assert batch[1] == [(3, 0)]


def test_rust_index_mmap_roundtrip(tmp_path: Path) -> None:
    codes = [123456789, 987654321, 0xDEADBEEF]
    idx = RustHammingIndex(codes)
    path = str(tmp_path / "hashes.bin")
    idx.save(path)

    loaded = RustHammingIndex.load_mmap(path)
    assert len(loaded) == 3
    assert loaded.query(0xDEADBEEF, 0) == [(2, 0)]


def test_resave_does_not_destroy_index(tmp_path: Path) -> None:
    path = tmp_path / "hashes.bin"
    RustHammingIndex([1, 2, 3]).save(str(path))
    loaded = RustHammingIndex.load_mmap(str(path))
    try:
        loaded.save(str(path))
    except OSError:
        pass  # Windows may refuse to replace a mapped file; the original stays intact
    assert path.stat().st_size == 24
