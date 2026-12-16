# 32 Road Networks: Fastest Python Shortest Paths

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/TvvT0712-nb/road-networks-shortest/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/TvvT0712-nb/road-networks-shortest/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Bounty: https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5

Multi-source Dijkstra over up to 32 directed road networks, in a single
self-contained `main.py` (Python standard library only). For each map it
writes the number of nodes reachable from any hub and the sum of their
shortest distances.

How it is fast:

- Input parsing: the input is plain decimal integers separated by one
  space or LF, so replacing both separators with commas makes it a JSON
  array that the C scanner in `_json` parses far faster than
  `split()` + `map(int, ...)`. Importing `json` itself would compile
  `json/*.py` on every run; `_json` is the C extension underneath it.
- Packed integers: edges are stored as `weight << 13 | target` and heap
  entries as `distance << 13 | node` (nodes are below 8192), so heap
  comparisons are single-integer compares in C via `_heapq`.
- Queue choice per map: with small weights many nodes share a distance,
  so a bucket dict keyed by distance with a heap over distinct distances
  beats one heap entry per relaxation; with large weights the packed
  binary heap wins. A strided sample of the weights decides.
- Dense maps (`m > 3*n*n`): only the shortest parallel road per
  `(u, v)` is kept, instead of relaxing every duplicate.

Run: `python3 -P -s main.py` — reads the one file in
`$MAKEFUN_INPUT_DIR` (default `/input`) and writes the matching `.out`
file to `$MAKEFUN_OUTPUT_DIR` (default `/output`).

Tests: `python3 test_main.py` (reference Dijkstra, edge cases, random maps).
