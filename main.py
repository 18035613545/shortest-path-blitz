import sys

try:
    import posix as _px
except ImportError:
    _px = None


def _solve_tiny(b: bytes, nl: int, n: int, m: int) -> bytes:
    inf = 1 << 75
    adj = [[] for _ in range(n)]
    it = map(int, b[nl + 1 :].split())
    for _ in range(m):
        adj[next(it)].append((next(it), next(it)))
    qs = list(zip(it, it))
    cache = {}
    for s, t in qs:
        if s != t and s not in cache:
            dist = [inf] * n
            dist[s] = 0
            active = {s}
            while active:
                u = min(active, key=dist.__getitem__)
                active.remove(u)
                du = dist[u]
                for v, w in adj[u]:
                    nd = du + w
                    if nd < dist[v]:
                        dist[v] = nd
                        active.add(v)
            cache[s] = dist
    _str = str
    return (
        "\n".join("0" if s == t else ("-1" if (d := cache[s][t]) == inf else _str(d)) for s, t in qs)
        + "\n"
    ).encode("ascii")


def _solve_bytes(b: bytes) -> bytes:
    if not b:
        return b""
    nl = b.find(10)
    if nl != -1:
        hdr = b[:nl].split()
        if len(hdr) == 3:
            if hdr[1] == b"0":
                it = map(int, b[nl + 1 :].split())
                return ("\n".join(["0" if s == t else "-1" for s, t in zip(it, it)]) + "\n").encode("ascii")
            if len(b) <= 4096:
                n = int(hdr[0])
                if n <= 256:
                    return _solve_tiny(b, nl, n, int(hdr[1]))
    p = __file__
    i = max(p.rfind("/"), p.rfind("\\"))
    d = p[:i] if i >= 0 else "."
    if not sys.path or sys.path[0] != d:
        sys.path.insert(0, d)
    import _s

    return _s.solve_bytes(b)


def solve() -> None:
    if _px is not None:
        in_dir = _px.environ.get(b"MAKEFUN_INPUT_DIR", b"/input")
        try:
            names = _px.listdir(in_dir)
        except OSError:
            names = ()
        if names:
            name = names[0] if len(names) == 1 else next(f for f in names if f.endswith(b".in"))
            fd = _px.open(in_dir + b"/" + name, _px.O_RDONLY)
            chunks = []
            _rd = _px.read
            while True:
                c = _rd(fd, 2097152)
                if not c:
                    break
                chunks.append(c)
            _px.close(fd)
            data = _solve_bytes(chunks[0] if len(chunks) == 1 else b"".join(chunks))
            if data:
                out_dir = _px.environ.get(b"MAKEFUN_OUTPUT_DIR", b"/output")
                stem = name[:-3] if name.endswith(b".in") else name
                ofd = _px.open(out_dir + b"/" + stem + b".out", _px.O_WRONLY | _px.O_CREAT | _px.O_TRUNC, 0o644)
                mv = memoryview(data)
                off = 0
                n_out = len(data)
                _wr = _px.write
                while off < n_out:
                    off += _wr(ofd, mv[off:])
                _px.close(ofd)
            return

    import os

    in_dir_s = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    try:
        names_s = os.listdir(in_dir_s)
    except OSError:
        names_s = ()
    if names_s:
        name_s = names_s[0] if len(names_s) == 1 else next(f for f in names_s if f.endswith(".in"))
        with open(in_dir_s + "/" + name_s, "rb") as f:
            b = f.read()
        data = _solve_bytes(b)
        if data:
            out_dir_s = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
            stem_s = name_s[:-3] if name_s.endswith(".in") else name_s
            with open(out_dir_s + "/" + stem_s + ".out", "wb") as f:
                f.write(data)
    else:
        data = _solve_bytes(sys.stdin.buffer.read())
        if data:
            sys.stdout.buffer.write(data)
            sys.stdout.buffer.flush()


if __name__ == "__main__":
    solve()
    if _px is not None:
        _px._exit(0)
    import os as _os

    _os._exit(0)
