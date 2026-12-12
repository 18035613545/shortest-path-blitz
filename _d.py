from _s import INF, format_dists


def _run_dial(adj, dist, s, targets, buckets, b_app):
    dist[s] = s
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
                                for bk in buckets:
                                    bk.clear()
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


def solve_dial(adj, n, by_src, self_srcs, full_flag, num_srcs, qs, qt, q) -> bytes:
    inf = INF
    buckets = [[] for _ in range(128)]
    b_app = [bk.append for bk in buckets]
    dists = [None] * n
    for s, targets in by_src.items():
        dist = [inf] * n
        _run_dial(adj, dist, s, targets, buckets, b_app)
        dists[s] = dist
    return format_dists(dists, by_src, self_srcs, full_flag, num_srcs, qs, qt, q)


def _run_bidir_pairs(adj, n, by_src):
    from _heapq import heappop, heappush

    inf = INF
    _pop = heappop
    _push = heappush
    _str = str
    radj = [[] for _ in range(n)]
    for u, au in enumerate(adj):
        for e in au:
            v = e & 32767
            radj[v].append(e - v + u)

    df = [inf] * n
    db = [inf] * n
    ans = {}
    for s, targets in by_src.items():
        if not adj[s]:
            for t in targets:
                ans[(s, t)] = "-1"
            continue
        for t in targets:
            if not radj[t]:
                ans[(s, t)] = "-1"
                continue
            df[s] = s
            db[t] = t
            tf, tb = [s], [t]
            tf_app, tb_app = tf.append, tb.append
            hf, hb = [s], [t]
            best = inf
            while hf and hb:
                if (hf[0] & ~32767) + (hb[0] & ~32767) >= best:
                    break
                if len(hf) <= len(hb):
                    x = _pop(hf)
                    u = x & 32767
                    if x == df[u]:
                        d = x - u
                        for e in adj[u]:
                            nd = d + e
                            v = e & 32767
                            if nd < df[v]:
                                df[v] = nd
                                tf_app(v)
                                _push(hf, nd)
                                bv = db[v]
                                if bv != inf:
                                    cand = (nd - v) + (bv - v)
                                    if cand < best:
                                        best = cand
                else:
                    x = _pop(hb)
                    u = x & 32767
                    if x == db[u]:
                        d = x - u
                        for e in radj[u]:
                            nd = d + e
                            v = e & 32767
                            if nd < db[v]:
                                db[v] = nd
                                tb_app(v)
                                _push(hb, nd)
                                fv = df[v]
                                if fv != inf:
                                    cand = (fv - v) + (nd - v)
                                    if cand < best:
                                        best = cand
            ans[(s, t)] = "-1" if best == inf else _str(best >> 15)
            for u in tf:
                df[u] = inf
            for u in tb:
                db[u] = inf
    return ans


def solve_bidir(adj, n, by_src, qs, qt, q, total_uniq) -> bytes:
    ans_pair = _run_bidir_pairs(adj, n, by_src)
    if q > total_uniq * 2:
        pairs = list(zip(qs, qt))
        ans_all = {(s, t): ("0" if s == t else ans_pair[(s, t)]) for s, t in set(pairs)}
        return ("\n".join(map(ans_all.__getitem__, pairs)) + "\n").encode("ascii")
    return ("\n".join(["0" if s == t else ans_pair[(s, t)] for s, t in zip(qs, qt)]) + "\n").encode("ascii")


def solve_repeat(adj, n, q, cand_dial, qlines, qs_pre, qt_pre) -> bytes:
    inf = INF
    _str = str
    FULL = ()
    line_pairs = {}
    by_src = {}
    full_flag = False
    for ql in set(qlines):
        sp = ql.split()
        if len(sp) != 2:
            continue
        s, t = int(sp[0]), int(sp[1])
        line_pairs[ql] = (s, t)
        if s != t:
            ts = by_src.get(s)
            if ts is None:
                by_src[s] = {t}
            elif ts is not FULL:
                ts.add(t)
                if len(ts) > 256:
                    by_src[s] = FULL
                    full_flag = True
    for s, t in zip(qs_pre, qt_pre):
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
        return ("0\n" * q).encode("ascii")

    num_srcs = len(by_src)
    total_uniq = 0 if full_flag else sum(map(len, by_src.values()))

    if num_srcs <= 16 and not full_flag and n >= 2000 and total_uniq <= 40 and total_uniq <= num_srcs * 8:
        ans_pair = _run_bidir_pairs(adj, n, by_src)
    elif num_srcs <= 16:
        dists = [None] * n
        if cand_dial:
            buckets = [[] for _ in range(128)]
            b_app = [bk.append for bk in buckets]
            for s, targets in by_src.items():
                dist = [inf] * n
                _run_dial(adj, dist, s, targets, buckets, b_app)
                dists[s] = dist
        else:
            from _m import dijk_targets
            from _s import _dijk_plain

            for s, targets in by_src.items():
                dist = [inf] * n
                if targets:
                    dijk_targets(adj, dist, s, targets)
                else:
                    _dijk_plain(adj, dist, s)
                dists[s] = dist
        ans_line = {
            ql: ("0" if s == t else ("-1" if (dt := dists[s][t]) == inf else _str(dt >> 15)))
            for ql, (s, t) in line_pairs.items()
        }
        if qs_pre:
            pre_out = [
                "0" if s == t else ("-1" if (dt := dists[s][t]) == inf else _str(dt >> 15))
                for s, t in zip(qs_pre, qt_pre)
            ]
            pre_out.extend(map(ans_line.__getitem__, qlines))
            return ("\n".join(pre_out) + "\n").encode("ascii")
        return ("\n".join(map(ans_line.__getitem__, qlines)) + "\n").encode("ascii")
    else:
        from _m import run_touched

        dist = [inf] * n
        ans_pair = {}
        extra = None
        if full_flag:
            extra = {}
            for s, t in line_pairs.values():
                if s != t and by_src[s] is FULL:
                    extra.setdefault(s, set()).add(t)
            for s, t in zip(qs_pre, qt_pre):
                if s != t and by_src[s] is FULL:
                    extra.setdefault(s, set()).add(t)
        for s, targets in by_src.items():
            q_targets = extra[s] if targets is FULL else targets
            if not adj[s]:
                for t in q_targets:
                    ans_pair[(s, t)] = "-1"
                continue
            touched = run_touched(adj, dist, s, targets)
            for t in q_targets:
                dt = dist[t]
                ans_pair[(s, t)] = "-1" if dt == inf else _str(dt >> 15)
            for u in touched:
                dist[u] = inf

    ans_line = {ql: ("0" if s == t else ans_pair[(s, t)]) for ql, (s, t) in line_pairs.items()}
    if qs_pre:
        pre_out = ["0" if s == t else ans_pair[(s, t)] for s, t in zip(qs_pre, qt_pre)]
        pre_out.extend(map(ans_line.__getitem__, qlines))
        return ("\n".join(pre_out) + "\n").encode("ascii")
    return ("\n".join(map(ans_line.__getitem__, qlines)) + "\n").encode("ascii")
