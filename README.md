# hashsearch

Find near-duplicate images, and measure both halves of the problem: which hash survives which edit, and when a clever index actually beats a simple scan.

## Quick start

    pip install -e .
    hashsearch path/to/images --radius 10

## How it works

Three 64-bit hashes (average, difference, DCT) and two exact indexes. The brute force index XORs and counts bits over a NumPy array. Multi-index hashing splits each code into four 16-bit bands: codes within distance r must have a band within r // 4, so only those candidates are compared. A randomized test checks both return identical results.

## Results

#### Robustness

231 tiles. Radius chosen so at most 0.1% of unrelated pairs match.

| hash | radius | JPEG q30 | half size | brighter | noise | crop 5% | rotate 5 deg |
|---|---|---|---|---|---|---|---|
| ahash | 5 | 100% | 100% | 100% | 99% | 81% | 58% |
| dhash | 6 | 88% | 99% | 100% | 81% | 62% | 23% |
| phash | 17 | 100% | 100% | 100% | 100% | 100% | 100% |

#### Search speed

Uniform random codes, median of 3 passes over 100 queries. Times in ms per query.

| codes | radius | brute force | multi-index |
|---|---|---|---|
| 10,000 | 3 | 0.010 | 0.002 |
| 10,000 | 7 | 0.010 | 0.011 |
| 10,000 | 11 | 0.010 | 0.082 |
| 10,000 | 15 | 0.010 | 0.415 |
| 100,000 | 3 | 0.070 | 0.003 |
| 100,000 | 7 | 0.071 | 0.070 |
| 100,000 | 11 | 0.073 | 0.466 |
| 100,000 | 15 | 0.072 | 2.210 |
| 1,000,000 | 3 | 1.006 | 0.023 |
| 1,000,000 | 7 | 1.006 | 0.513 |
| 1,000,000 | 11 | 1.079 | 4.901 |
| 1,000,000 | 15 | 1.143 | 22.083 |

Takeaways: pHash was the most robust of the three on these edits. The multi-index wins clearly at small radius on large sets and **loses** to brute force at large radius, because the number of band neighbours to probe grows combinatorially. pHash's best radius here (17) is in the range where brute force is the right choice, so the command line's default of 10 is stricter than the benchmark's setting.

Reproduce with `python -m benchmarks.run`. Times depend on the machine.

## Limitations

- Tiles come from 13 sample photos, so unrelated pairs are less varied than in a real collection.
- Speed tests use uniform random codes. Real hashes cluster, which makes index buckets fuller.
- Not robust to large crops or rotations.

## Further reading

Norouzi, Punjani and Fleet, "Fast Search in Hamming Space with Multi-Index Hashing", CVPR 2012.

## Development

    pip install -e '.[dev]'
    ruff check .
    pytest

## License

MIT

## Rust Native Engine (`v0.2`)

`hashsearch._core` provides a native Rust extension (PyO3 + Maturin) for high-throughput exact Hamming search:

- **Bit counting**: Uses `u64::count_ones()` over contiguous `u64` slices. The default build does not emit `POPCNT`; set `RUSTFLAGS="-C target-cpu=native"` to enable it on your machine. The command-line tool uses the Python index, not this engine.
- **Multi-core Batching**: `query_batch()` releases the Python GIL and parallelizes queries across CPU cores with `rayon`.
- **Zero-Copy `mmap` Persistence**: `save()` and `load_mmap()` persist raw 64-bit hash arrays to disk for near-instant startup on 10M+ image indexes.