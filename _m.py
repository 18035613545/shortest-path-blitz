from _heapq import heappop, heappush

from _s import INF, _dijk_plain, format_dists


def dijk_targets(adj, dist, s, targets):
    dist[s] = s
    h = [s]
    _pop = heappop
    _push = heappush
    if len(targets) == 1:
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


def run_touched(adj, dist, s, targets):
    dist[s] = s
    touched = [s]
    t_app = touched.append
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
                        t_app(v)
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
                        t_app(v)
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
                        t_app(v)
                        dist[v] = nd
                        _push(h, nd)
    return touched


def solve_mixed(adj, n, by_src, self_srcs, full_flag, num_srcs, qs, qt, q) -> bytes:
    inf = INF
    dists = [None] * n
    for s, targets in by_src.items():
        dist = [inf] * n
        if targets:
            dijk_targets(adj, dist, s, targets)
        else:
            _dijk_plain(adj, dist, s)
        dists[s] = dist
    return format_dists(dists, by_src, self_srcs, full_flag, num_srcs, qs, qt, q)


def solve_many(adj, n, by_src, full_flag, qs, qt) -> bytes:
    inf = INF
    _str = str
    FULL = ()
    extra = None
    if full_flag:
        extra = {}
        for s, t in zip(qs, qt):
            if s != t and by_src[s] is FULL:
                ts = extra.get(s)
                if ts is None:
                    extra[s] = {t}
                else:
                    ts.add(t)

    dist = [inf] * n
    ans = {}
    for s, targets in by_src.items():
        q_targets = extra[s] if targets is FULL else targets
        if not adj[s]:
            for t in q_targets:
                ans[(s, t)] = "-1"
            continue
        touched = run_touched(adj, dist, s, targets)
        for t in q_targets:
            dt = dist[t]
            ans[(s, t)] = "-1" if dt == inf else _str(dt >> 15)
        for u in touched:
            dist[u] = inf

    return ("\n".join(["0" if s == t else ans[(s, t)] for s, t in zip(qs, qt)]) + "\n").encode("ascii")
