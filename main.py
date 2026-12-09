import gc
import os
import sys
from _heapq import heappop, heappush
from itertools import islice


class _JsonCtx:
    strict = False
    object_hook = None
    object_pairs_hook = None
    parse_float = float
    parse_int = int
    parse_constant = None


def _run_dijkstra_packed(adj, dist, s, targets):
    dist[s] = s
    h = [s]
    _pop = heappop
    _push = heappush

    if not targets:
        while h:
            x = _pop(h)
            u = x & 32767
            if x == dist[u]:
                d = x - u
                for e in adj[u]:
                    nd = d + e
                    v = e & 32767
                    if nd < dist[v]:
                        dist[v] = nd
                        _push(h, nd)
    elif len(targets) == 1:
        single_t = next(iter(targets))
        while h:
            x = _pop(h)
            u = x & 32767
            if x == dist[u]:
                if u == single_t:
                    return
                d = x - u
                for e in adj[u]:
                    nd = d + e
                    v = e & 32767
                    if nd < dist[v]:
                        dist[v] = nd
                        _push(h, nd)
    else:
        rem = len(targets)
        while h:
            x = _pop(h)
            u = x & 32767
            if x == dist[u]:
                if u in targets:
                    rem -= 1
                    if rem == 0:
                        return
                d = x - u
                for e in adj[u]:
                    nd = d + e
                    v = e & 32767
                    if nd < dist[v]:
                        dist[v] = nd
                        _push(h, nd)


def _run_dial_packed(adj, dist, s, targets):
    dist[s] = s
    buckets = [[] for _ in range(128)]
    b_app = [bk.append for bk in buckets]
    buckets[0].append(s)
    cur_shift = 0
    idx = 0
    empty = 0

    if not targets:
        while empty < 128:
            bkt = buckets[idx]
            if bkt:
                empty = 0
                for u in bkt:
                    if dist[u] == cur_shift + u:
                        for e in adj[u]:
                            nd = cur_shift + e
                            v = e & 32767
                            if nd < dist[v]:
                                dist[v] = nd
                                b_app[(nd >> 15) & 127](v)
                bkt.clear()
            else:
                empty += 1
            idx = (idx + 1) & 127
            cur_shift += 32768
    elif len(targets) == 1:
        single_t = next(iter(targets))
        while empty < 128:
            bkt = buckets[idx]
            if bkt:
                empty = 0
                for u in bkt:
                    if dist[u] == cur_shift + u:
                        if u == single_t:
                            return
                        for e in adj[u]:
                            nd = cur_shift + e
                            v = e & 32767
                            if nd < dist[v]:
                                dist[v] = nd
                                b_app[(nd >> 15) & 127](v)
                bkt.clear()
            else:
                empty += 1
            idx = (idx + 1) & 127
            cur_shift += 32768
    else:
        rem = len(targets)
        while empty < 128:
            bkt = buckets[idx]
            if bkt:
                empty = 0
                for u in bkt:
                    if dist[u] == cur_shift + u:
                        if u in targets:
                            rem -= 1
                            if rem == 0:
                                return
                        for e in adj[u]:
                            nd = cur_shift + e
                            v = e & 32767
                            if nd < dist[v]:
                                dist[v] = nd
                                b_app[(nd >> 15) & 127](v)
                bkt.clear()
            else:
                empty += 1
            idx = (idx + 1) & 127
            cur_shift += 32768


def _run_dijkstra_touched(adj, dist, s, targets, inf):
    dist[s] = s
    touched = [s]
    t_append = touched.append
    h = [s]
    _pop = heappop
    _push = heappush

    if not targets:
        while h:
            x = _pop(h)
            u = x & 32767
            if x == dist[u]:
                d = x - u
                for e in adj[u]:
                    nd = d + e
                    v = e & 32767
                    if nd < dist[v]:
                        if dist[v] == inf:
                            t_append(v)
                        dist[v] = nd
                        _push(h, nd)
    elif len(targets) == 1:
        single_t = next(iter(targets))
        while h:
            x = _pop(h)
            u = x & 32767
            if x == dist[u]:
                if u == single_t:
                    return touched
                d = x - u
                for e in adj[u]:
                    nd = d + e
                    v = e & 32767
                    if nd < dist[v]:
                        if dist[v] == inf:
                            t_append(v)
                        dist[v] = nd
                        _push(h, nd)
    else:
        rem = len(targets)
        while h:
            x = _pop(h)
            u = x & 32767
            if x == dist[u]:
                if u in targets:
                    rem -= 1
                    if rem == 0:
                        return touched
                d = x - u
                for e in adj[u]:
                    nd = d + e
                    v = e & 32767
                    if nd < dist[v]:
                        if dist[v] == inf:
                            t_append(v)
                        dist[v] = nd
                        _push(h, nd)
    return touched


def _write_output(out_path, out: str) -> None:
    data = out.encode("ascii")
    if out_path is not None:
        with open(out_path, "wb") as f:
            f.write(data)
    else:
        sys.stdout.buffer.write(data)


def solve() -> None:
    gc.disable()

    try:
        names = os.listdir("/input")
    except OSError:
        names = ()

    if names:
        name = names[0] if len(names) == 1 else next(f for f in names if f.endswith(".in"))
        with open("/input/" + name, "rb") as f:
            b = f.read()
        out_path = "/output/" + (name[:-3] if name.endswith(".in") else name) + ".out"
    else:
        b = sys.stdin.buffer.read()
        out_path = None

    if not b:
        return

    nl = b.find(10)
    if nl != -1:
        hdr = b[:nl].split()
        if len(hdr) == 3 and hdr[1] == b"0":
            it = map(int, b[nl + 1 :].split())
            _write_output(out_path, "\n".join(["0" if s == t else "-1" for s, t in zip(it, it)]) + "\n")
            return

    nums = None
    lb = len(b)
    if lb > 4096:
        try:
            import _json

            s_json = "[" + b.strip().translate(bytes.maketrans(b" \n\r\t", b",,,,")).decode("ascii") + "]"
            nums, end = _json.make_scanner(_JsonCtx())(s_json, 0)
            if end != len(s_json):
                nums = None
        except Exception:
            nums = None

    it = iter(nums) if nums is not None else map(int, b.split())
    n = next(it)
    m = next(it)
    q = next(it)

    if m == 0:
        _write_output(out_path, "\n".join(["0" if s == t else "-1" for s, t in zip(it, it)]) + "\n")
        return

    adj = [[] for _ in range(n)]
    eit = islice(it, 3 * m)
    for u, v, w in zip(eit, eit, eit):
        adj[u].append((w << 15) | v)

    pairs = list(zip(it, it))
    FULL = ()
    by_src = {}
    full_flag = False
    uniq = None
    if q > 1024 and len(set(pairs[:256])) < 128:
        uniq = set(pairs)
        src_iter = uniq
    else:
        src_iter = pairs

    for s, t in src_iter:
        if s != t:
            ts = by_src.get(s)
            if ts is None:
                by_src[s] = {t}
            elif ts is not FULL:
                ts.add(t)
                if len(ts) > 256:
                    by_src[s] = FULL
                    full_flag = True

    if not by_src:
        _write_output(out_path, "0\n" * q)
        return

    inf = 1 << 75
    num_srcs = len(by_src)
    _str = str

    if num_srcs <= 16:
        use_dial = (
            nums is not None
            and lb < 13 * (m + q)
            and max(islice(nums, 5, 3 + 3 * m, 3)) <= 64
        )
        dists = [None] * n
        if use_dial:
            for s, targets in by_src.items():
                dist = [inf] * n
                _run_dial_packed(adj, dist, s, targets)
                dists[s] = dist
        else:
            for s, targets in by_src.items():
                dist = [inf] * n
                _run_dijkstra_packed(adj, dist, s, targets)
                dists[s] = dist

        if full_flag or q <= sum(map(len, by_src.values())) * 2:
            out = (
                "\n".join(
                    [
                        "0"
                        if s == t
                        else ("-1" if (dt := dists[s][t]) == inf else _str(dt >> 15))
                        for s, t in pairs
                    ]
                )
                + "\n"
            )
        else:
            if uniq is None:
                uniq = set(pairs)
            ans = {}
            for p in uniq:
                s, t = p
                if s == t:
                    ans[p] = "0"
                else:
                    dt = dists[s][t]
                    ans[p] = "-1" if dt == inf else _str(dt >> 15)
            out = "\n".join(map(ans.__getitem__, pairs)) + "\n"
    else:
        extra = None
        if full_flag:
            extra = {}
            for s, t in pairs:
                if s != t and by_src[s] is FULL:
                    ts = extra.get(s)
                    if ts is None:
                        extra[s] = {t}
                    else:
                        ts.add(t)

        dist = [inf] * n
        ans = {}
        for s, targets in by_src.items():
            touched = _run_dijkstra_touched(adj, dist, s, targets, inf)
            q_targets = extra[s] if targets is FULL else targets
            for t in q_targets:
                dt = dist[t]
                ans[(s, t)] = "-1" if dt == inf else _str(dt >> 15)
            for u in touched:
                dist[u] = inf

        out = "\n".join(["0" if s == t else ans[(s, t)] for s, t in pairs]) + "\n"

    _write_output(out_path, out)


if __name__ == "__main__":
    solve()
