### Robustness

231 tiles. Radius chosen so at most 0.1% of unrelated pairs match.

| hash | radius | JPEG q30 | half size | brighter | noise | crop 5% | rotate 5 deg |
|---|---|---|---|---|---|---|---|
| ahash | 5 | 100% | 100% | 100% | 99% | 81% | 58% |
| dhash | 6 | 88% | 99% | 100% | 81% | 62% | 23% |
| phash | 17 | 100% | 100% | 100% | 100% | 100% | 100% |

### Search speed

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
