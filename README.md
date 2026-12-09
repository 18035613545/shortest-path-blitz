# Shortest Path Blitz: Fastest Solver Wins

[![Competition](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![Rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/18035613545/shortest-path-blitz/rank.svg)](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![Reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/18035613545/shortest-path-blitz/reward.svg)](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Pure Python 3.13 standard-library entry for [Shortest Path Blitz: Fastest Solver Wins](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) ([bounty page](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)) on make.fun.

## Overview

Exact integer single-source shortest path solver (`main.py`) for large sparse directed graphs with non-negative integer edge weights (`0 <= w <= 10^12`, exact arbitrary-precision integer sums beyond `2^53`).

- **I/O**: Reads `/input/<id>.in` and writes `/output/<id>.out` in grading environments, falling back to `sys.stdin.buffer` / `sys.stdout` when `/input` is absent.
- **Architecture**:
  - Minimal C-extension-only startup imports (`gc`, `os`, `sys`, `_heapq`, `itertools.islice`) with generational GC disabled during execution.
  - Pure C `list(map(int, b.split()))` integer parsing with zero-edge header fast path and CPython 3.13 specialized `w * 32768 + v` streaming graph construction.
  - Pre-shifted algebraic bit-packing (`(dist << 15) | node`) for zero-tuple, zero-shift Dijkstra relaxation and binary zero-encoding `'wb'` output.
  - Zero-overhead small-weight detection (`max_w <= 64`) routing to a 128-slot `FOR_ITER_LIST` Dial ring-bucket engine on zero-edge-heavy graphs.
  - Adaptive multi-source handling: 256-target cutoff with scalar/counter early exit, branchless `touched`-list reset for high-source-count graphs, 256-sample high-duplication query deduplication, and branchless direct-array output paths.

## License

MIT — see [LICENSE](./LICENSE).
