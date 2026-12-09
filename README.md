# Shortest Path Blitz: Fastest Solver Wins

[![Competition](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![Rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/18035613545/shortest-path-blitz/rank.svg)](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![Reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/18035613545/shortest-path-blitz/reward.svg)](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Pure Python 3.13 standard-library entry for [Shortest Path Blitz: Fastest Solver Wins](https://make.fun/c/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) on make.fun.

## Overview

Exact integer single-source shortest path solver (`main.py`) for large sparse directed graphs with non-negative integer edge weights (`0 <= w <= 10^12`, exact arbitrary-precision integer sums beyond `2^53`).

- **I/O**: Reads `/input/<id>.in` and writes `/output/<id>.out` in grading environments, falling back to `sys.stdin.buffer` / `sys.stdout` when `/input` is absent.
- **Architecture**:
  - Minimal startup imports (`gc`, `os`, `sys`, `_heapq`, `itertools.islice`) with generational GC disabled during execution.
  - Lazy C-level `_json.make_scanner` integer parsing for large inputs with streaming graph construction and zero-edge fast path.
  - Pre-shifted algebraic bit-packing (`(dist << 15) | node`) for zero-tuple, zero-shift Dijkstra relaxation.
  - Zero-overhead small-weight detection routing to a 128-slot Dial ring-bucket engine on low-weight / zero-edge-heavy graphs.
  - Adaptive multi-source handling: 256-target cutoff with scalar/counter early exit, reusable `dist` array with `touched` list reset for high-source-count graphs, and dual output paths for normal vs. high-duplication queries.

## License

MIT — see [LICENSE](./LICENSE).
