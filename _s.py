import gc
from itertools import islice

INF = 1 << 75


def _dijk_plain(adj, dist, s):
    from _heapq import heappop, heappush

    dist[s] = s
    h = [s]
    _pop = heappop
    _push = heappush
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


def _dijk_full(adj, n, s, has_hub, hub_u, dH, can_lazy):
    from _heapq import heapify, heappop, heappush

    inf = INF
    dist = [inf] * n
    dist[s] = s
    h = [s]
    _pop = heappop
    _push = heappush
    _hfy = heapify
    hit_off = inf

    while h:
        x = _pop(h)
        u = x & 32767
        if x == dist[u]:
            if u == hub_u:
                if dH is None:
                    if not can_lazy:
                        hub_u = -1
                    else:
                        dH, _, _ = _dijk_full(adj, n, hub_u, True, -1, None, False)
                        hit_off = x - u
                        break
                else:
                    hit_off = x - u
                    break
            while True:
                au = adj[u]
                la = len(au)
                if la == 0:
                    break
                if la == 1:
                    e = au[0]
                    nd = x - u + e
                    v = e & 32767
                    if nd < dist[v]:
                        dist[v] = nd
                        if v != hub_u and (not h or nd <= h[0]):
                            x = nd
                            u = v
                            continue
                        if adj[v] or v == hub_u:
                            _push(h, nd)
                    break
                d = x - u
                if has_hub and la > 128 and la > len(h):
                    h_app = h.append
                    for e in au:
                        nd = d + e
                        v = e & 32767
                        if nd < dist[v]:
                            dist[v] = nd
                            if v == hub_u:
                                h_app(nd)
                            else:
                                av = adj[v]
                                if av:
                                    if len(av) == 1:
                                        e2 = av[0]
                                        nd2 = nd - v + e2
                                        w = e2 & 32767
                                        if nd2 < dist[w]:
                                            dist[w] = nd2
                                            if adj[w] or w == hub_u:
                                                h_app(nd2)
                                    else:
                                        h_app(nd)
                    if h:
                        _hfy(h)
                else:
                    for e in au:
                        nd = d + e
                        v = e & 32767
                        if nd < dist[v]:
                            dist[v] = nd
                            if adj[v] or v == hub_u:
                                _push(h, nd)
                break

    if hit_off == inf:
        return dist, inf, dH

    off = hit_off
    while h:
        x = _pop(h)
        u = x & 32767
        if x == dist[u] and x < off + dH[u]:
            while True:
                au = adj[u]
                la = len(au)
                if la == 0:
                    break
                if la == 1:
                    e = au[0]
                    nd = x - u + e
                    v = e & 32767
                    if nd < dist[v] and nd < off + dH[v]:
                        dist[v] = nd
                        if not h or nd <= h[0]:
                            x = nd
                            u = v
                            continue
                        if adj[v]:
                            _push(h, nd)
                    break
                d = x - u
                if has_hub and la > 128 and la > len(h):
                    h_app = h.append
                    for e in au:
                        nd = d + e
                        v = e & 32767
                        if nd < dist[v] and nd < off + dH[v]:
                            dist[v] = nd
                            av = adj[v]
                            if av:
                                if len(av) == 1:
                                    e2 = av[0]
                                    nd2 = nd - v + e2
                                    w = e2 & 32767
                                    if nd2 < dist[w] and nd2 < off + dH[w]:
                                        dist[w] = nd2
                                        if adj[w]:
                                            h_app(nd2)
                                else:
                                    h_app(nd)
                    if h:
                        _hfy(h)
                else:
                    for e in au:
                        nd = d + e
                        v = e & 32767
                        if nd < dist[v] and nd < off + dH[v]:
                            dist[v] = nd
                            if adj[v]:
                                _push(h, nd)
                break
    return dist, hit_off, dH


def _patch_prefix(res, qs, qt, prefix_override, inter_nodes):
    _idx = qt.index
    for iv in inter_nodes:
        j = 0
        try:
            while True:
                j = _idx(iv, j)
                ov = prefix_override.get((qs[j], iv))
                if ov is not None:
                    res[j] = ov
                j += 1
        except ValueError:
            pass


def format_dists(dists, by_src, self_srcs, full_flag, num_srcs, qs, qt, q) -> bytes:
    inf = INF
    _str = str
    if full_flag or q <= sum(map(len, by_src.values())) * 2:
        if self_srcs is None or self_srcs.issubset(by_src):
            if num_srcs == 1:
                d0 = dists[next(iter(by_src))]
                return ("\n".join(["-1" if (dt := d0[t]) == inf else _str(dt >> 15) for t in qt]) + "\n").encode("ascii")
            return ("\n".join(["-1" if (dt := dists[s][t]) == inf else _str(dt >> 15) for s, t in zip(qs, qt)]) + "\n").encode("ascii")
        return (
            "\n".join(["0" if s == t else ("-1" if (dt := dists[s][t]) == inf else _str(dt >> 15)) for s, t in zip(qs, qt)])
            + "\n"
        ).encode("ascii")
    pairs = list(zip(qs, qt))
    ans = {}
    for p in set(pairs):
        s, t = p
        ans[p] = "0" if s == t else ("-1" if (dt := dists[s][t]) == inf else _str(dt >> 15))
    return ("\n".join(map(ans.__getitem__, pairs)) + "\n").encode("ascii")


def solve_bytes(b: bytes) -> bytes:
    gc.disable()
    lb = len(b)
    nl = b.find(10)
    if nl == -1:
        return b""
    hdr = b[:nl].split()
    if len(hdr) != 3:
        it = map(int, b.split())
        n, m, q = next(it), next(it), next(it)
        if m == 0:
            return ("\n".join(["0" if s == t else "-1" for s, t in zip(it, it)]) + "\n").encode("ascii")
        adj = [[] for _ in range(n)]
        eit = islice(it, 3 * m)
        for u, v, w in zip(eit, eit, eit):
            adj[u].append(w * 32768 + v)
        q_arr = list(it)
        qs, qt = q_arr[0::2], q_arr[1::2]
        cand_dial = False
    else:
        n, m, q = int(hdr[0]), int(hdr[1]), int(hdr[2])
        if m == 0:
            it = map(int, b[nl + 1 :].split())
            return ("\n".join(["0" if s == t else "-1" for s, t in zip(it, it)]) + "\n").encode("ascii")
        adj = [[] for _ in range(n)]
        cand_dial = lb < 13 * (m + q)
        pos = nl + 1
        edges_rem = m
        qs, qt = [], []
        qs_ext, qt_ext = qs.extend, qt.extend
        while edges_rem > 0 and pos < lb:
            end = pos + 65536
            if end < lb:
                end = b.find(10, end)
                if end == -1:
                    end = lb
            else:
                end = lb
            toks = b[pos:end].split()
            pos = end + 1
            lt = len(toks)
            if not lt:
                continue
            take = edges_rem * 3
            it = map(int, toks)
            if lt <= take:
                if cand_dial:
                    for u, v, w in zip(it, it, it):
                        if w > 64:
                            cand_dial = False
                        adj[u].append(w * 32768 + v)
                else:
                    for u, v, w in zip(it, it, it):
                        adj[u].append(w * 32768 + v)
                edges_rem -= lt // 3
            else:
                eit = islice(it, take)
                if cand_dial:
                    for u, v, w in zip(eit, eit, eit):
                        if w > 64:
                            cand_dial = False
                        adj[u].append(w * 32768 + v)
                else:
                    for u, v, w in zip(eit, eit, eit):
                        adj[u].append(w * 32768 + v)
                rest = list(it)
                qs_ext(rest[0::2])
                qt_ext(rest[1::2])
                edges_rem = 0
                break

        if q > 1024 and lb - pos > 4096:
            sample = b[pos : pos + 4096].splitlines()[:-1]
            if len(sample) > 128 and len(set(sample[:128])) < 64:
                import _d

                return _d.solve_repeat(adj, n, q, cand_dial, b[pos:].splitlines(), qs, qt)

        while pos < lb:
            end = pos + 65536
            if end < lb:
                end = b.find(10, end)
                if end == -1:
                    end = lb
            else:
                end = lb
            toks = b[pos:end].split()
            pos = end + 1
            if toks:
                arr = list(map(int, toks))
                qs_ext(arr[0::2])
                qt_ext(arr[1::2])

    inf = INF
    _str = str
    FULL = ()
    srcs_set = set(qs)
    if len(srcs_set) <= 16 and q > 512 and all(qs.count(s) > 256 for s in srcs_set):
        by_src = dict.fromkeys(srcs_set, FULL)
        full_flag = all_full = True
        self_srcs = None
    else:
        by_src = {}
        self_srcs = None
        full_flag = False
        for s, t in zip(qs, qt):
            if s != t:
                ts = by_src.get(s)
                if ts is None:
                    by_src[s] = {t}
                elif ts is not FULL:
                    ts.add(t)
                    if len(ts) > 256:
                        by_src[s] = FULL
                        full_flag = True
            else:
                if self_srcs is None:
                    self_srcs = {s}
                else:
                    self_srcs.add(s)
        if not by_src:
            return ("0\n" * q).encode("ascii")
        all_full = full_flag and all(ts is FULL for ts in by_src.values())

    num_srcs = len(by_src)
    if num_srcs > 16:
        import _m

        return _m.solve_many(adj, n, by_src, full_flag, qs, qt)

    if cand_dial:
        import _d

        return _d.solve_dial(adj, n, by_src, self_srcs, full_flag, num_srcs, qs, qt, q)

    if not full_flag and n >= 2000:
        total_uniq = sum(map(len, by_src.values()))
        if total_uniq <= 40 and total_uniq <= num_srcs * 8:
            import _d

            return _d.solve_bidir(adj, n, by_src, qs, qt, q, total_uniq)

    if not all_full:
        import _m

        return _m.solve_mixed(adj, n, by_src, self_srcs, full_flag, num_srcs, qs, qt, q)

    # Full-search adaptive engine: Forced Deg-1 Alias + Hub Reuse + Road-Grid Fast Path
    srcs = list(by_src)
    src_set = set(srcs)
    alias = {}
    alias_path = {}
    active = []
    for s in srcs:
        cur = s
        wsum = 0
        seen = {s}
        steps = []
        found = None
        while len(steps) < 16:
            au = adj[cur]
            if len(au) != 1:
                break
            e = au[0]
            v = e & 32767
            if v in seen:
                break
            wsum += e - v
            cur = v
            if cur in src_set:
                anc, aw = cur, wsum
                full_steps = list(steps)
                while anc in alias:
                    full_steps.append((anc, aw))
                    for iv, iw in alias_path[anc]:
                        full_steps.append((iv, aw + iw))
                    a2, w2 = alias[anc]
                    anc, aw = a2, aw + w2
                if anc != s:
                    found = (anc, aw, full_steps)
                break
            steps.append((cur, wsum))
            seen.add(cur)
        if found is not None:
            alias[s] = (found[0], found[1])
            alias_path[s] = found[2]
        else:
            active.append(s)

    prefix_override = {}
    inter_nodes = set()
    if alias:
        for s in list(alias):
            anc, ws = alias[s]
            if anc in alias:
                full_steps = list(alias_path[s])
                while anc in alias:
                    full_steps.append((anc, ws))
                    for iv, iw in alias_path[anc]:
                        full_steps.append((iv, ws + iw))
                    a2, w2 = alias[anc]
                    anc, ws = a2, ws + w2
                alias[s] = (anc, ws)
                alias_path[s] = full_steps
        for s, stps in alias_path.items():
            for iv, iw in stps:
                if (s, iv) not in prefix_override:
                    prefix_override[(s, iv)] = _str(iw >> 15)
                    inter_nodes.add(iv)

    step = n >> 6 or 1
    has_deg01 = any(len(a) <= 1 for a in adj[::step])
    best_h = -1
    best_d = 128
    for u, au in enumerate(adj):
        la = len(au)
        if la > best_d:
            best_d = la
            best_h = u
    has_hub = best_h != -1

    if not has_deg01 and not has_hub and not alias:
        dists = [None] * n
        for s in active:
            dist = [inf] * n
            _dijk_plain(adj, dist, s)
            dists[s] = dist
        return format_dists(dists, by_src, self_srcs, True, num_srcs, qs, qt, q)

    active.sort(key=lambda u: len(adj[u]), reverse=True)
    n_act = len(active)
    hub_u = best_h if (has_hub and n_act >= 2 and (best_h in active or best_d > 256)) else -1
    dH = None
    dists = [None] * n
    offs = None

    for idx_s, s in enumerate(active):
        if s == hub_u:
            dist, _, _ = _dijk_full(adj, n, s, True, -1, None, False)
            dists[s] = dist
            dH = dist
        else:
            can_lazy = dH is None and hub_u >= 0 and (idx_s + 1 < n_act)
            cur_hub = hub_u if (dH is not None or can_lazy) else -1
            dist, off, dH = _dijk_full(adj, n, s, has_hub, cur_hub, dH, can_lazy)
            dists[s] = dist
            if off != inf:
                if offs is None:
                    offs = [inf] * n
                offs[s] = off

    need_self = self_srcs is not None and not self_srcs.issubset(by_src)

    if offs is None and not alias:
        if not need_self:
            if n_act == 1:
                d0 = dists[active[0]]
                return ("\n".join(["-1" if (dt := d0[t]) == inf else _str(dt >> 15) for t in qt]) + "\n").encode("ascii")
            return ("\n".join(["-1" if (dt := dists[s][t]) == inf else _str(dt >> 15) for s, t in zip(qs, qt)]) + "\n").encode("ascii")
        return (
            "\n".join(["0" if s == t else ("-1" if (dt := dists[s][t]) == inf else _str(dt >> 15)) for s, t in zip(qs, qt)])
            + "\n"
        ).encode("ascii")

    if offs is None:
        off_arr = [0] * n
        for s, (anc, ws) in alias.items():
            dists[s] = dists[anc]
            off_arr[s] = ws
        if n_act == 1 and not need_self:
            d0 = dists[active[0]]
            res = ["0" if s == t else ("-1" if (dt := d0[t]) == inf else _str((dt + off_arr[s]) >> 15)) for s, t in zip(qs, qt)]
        else:
            res = ["0" if s == t else ("-1" if (dt := dists[s][t]) == inf else _str((dt + off_arr[s]) >> 15)) for s, t in zip(qs, qt)]
        if prefix_override:
            _patch_prefix(res, qs, qt, prefix_override, inter_nodes)
        return ("\n".join(res) + "\n").encode("ascii")

    if not alias and not need_self:
        return (
            "\n".join(
                [
                    "-1" if (a := d1 if (d1 := dists[s][t]) <= (c := offs[s] + dH[t]) else c) == inf else _str(a >> 15)
                    for s, t in zip(qs, qt)
                ]
            )
            + "\n"
        ).encode("ascii")

    a_off = [0] * n
    for s, (anc, ws) in alias.items():
        dists[s] = dists[anc]
        offs[s] = offs[anc]
        a_off[s] = ws
    res = [
        "0"
        if s == t
        else (
            "-1"
            if (a := d1 if (d1 := dists[s][t]) <= (c := offs[s] + dH[t]) else c) == inf
            else _str((a + a_off[s]) >> 15)
        )
        for s, t in zip(qs, qt)
    ]
    if prefix_override:
        _patch_prefix(res, qs, qt, prefix_override, inter_nodes)
    return ("\n".join(res) + "\n").encode("ascii")
