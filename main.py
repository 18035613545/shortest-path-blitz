import heapq
import os
import sys


def solve() -> None:
    try:
        names = os.listdir("/input")
    except OSError:
        names = ()

    if names:
        name = names[0] if len(names) == 1 else next(f for f in names if f.endswith(".in"))
        with open("/input/" + name, "rb") as f:
            data = f.read()
        out_path = "/output/" + (name[:-3] if name.endswith(".in") else name) + ".out"
    else:
        data = sys.stdin.buffer.read()
        out_path = None

    if not data:
        return

    it = map(int, data.split())
    n = next(it)
    m = next(it)
    q = next(it)

    adj: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    for _ in range(m):
        u = next(it)
        v = next(it)
        w = next(it)
        adj[u].append((v, w))

    queries: list[tuple[int, int]] = []
    by_src: dict[int, set[int]] = {}
    for _ in range(q):
        s = next(it)
        t = next(it)
        queries.append((s, t))
        if s != t:
            ts = by_src.get(s)
            if ts is None:
                by_src[s] = {t}
            else:
                ts.add(t)

    inf = 1 << 75
    ans_map: dict[tuple[int, int], int] = {}
    heappush = heapq.heappush
    heappop = heapq.heappop

    for s, targets in by_src.items():
        dist = [inf] * n
        dist[s] = 0
        h = [(0, s)]
        rem = len(targets)

        while h:
            d, u = heappop(h)
            if d != dist[u]:
                continue
            if u in targets:
                ans_map[(s, u)] = d
                rem -= 1
                if rem == 0:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(h, (nd, v))

    out_lines: list[str] = []
    for s, t in queries:
        if s == t:
            out_lines.append("0")
        else:
            d = ans_map.get((s, t))
            out_lines.append("-1" if d is None else str(d))

    result = "\n".join(out_lines) + "\n"
    if out_path is not None:
        with open(out_path, "wb") as f:
            f.write(result.encode("ascii"))
    else:
        sys.stdout.write(result)


if __name__ == "__main__":
    solve()
