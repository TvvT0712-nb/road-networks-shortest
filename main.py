import os
from _heapq import heappush, heappop
from _json import make_scanner


class _Ctx:
    pass


_ctx = _Ctx()
_ctx.object_hook = None
_ctx.object_pairs_hook = None
_ctx.parse_float = float
_ctx.parse_int = int
_ctx.parse_constant = int
_ctx.strict = True
_ctx.memo = {}
_scan = make_scanner(_ctx)
_TABLE = bytes.maketrans(b" \n", b",,")


def solve(data):
    # The input is plain decimal integers separated by one space or LF.
    # Turning both separators into commas makes it a JSON array, which the
    # C scanner in _json parses far faster than split()+map(int, ...).
    # (Importing json itself would compile json/*.py on every run; _json is
    # the C extension underneath it and needs only this context object.)
    if data.endswith(b"\n"):
        data = data[:-1]
    nums = _scan("[" + data.translate(_TABLE).decode() + "]", 0)[0]
    out = []
    i = 1
    push = heappush
    pop = heappop
    for _ in range(nums[0]):
        n, m, s = nums[i], nums[i + 1], nums[i + 2]
        i += 3
        hubs = nums[i:i + s]
        i += s
        if s == n:
            i += 3 * m
            out.append(f"{n} 0")
            continue
        end = i + 3 * m
        # Packed edges: weight in the high bits, target node in low 13
        # (n <= 5000 < 8192). Packed heap entries: distance << 13 | node,
        # so heap comparisons are single-integer compares in C.
        adj = [[] for _ in range(n)]
        if m > 3 * n * n:
            # Dense map: most roads are parallel duplicates. Keeping only
            # the shortest road per (u, v) costs a dict update per road
            # but saves relaxing every duplicate.
            dicts = [{} for _ in range(n)]
            for u, v, w in zip(nums[i:end:3], nums[i + 1:end:3], nums[i + 2:end:3]):
                d = dicts[u]
                if w < d.get(v, 1 << 30):
                    d[v] = w
            for u, d in enumerate(dicts):
                adj[u] = [(w << 13) | v for v, w in d.items()]
        else:
            for u, v, w in zip(nums[i:end:3], nums[i + 1:end:3], nums[i + 2:end:3]):
                adj[u].append((w << 13) | v)
        # Queue choice is a performance heuristic only (both queues are
        # exact): with small weights many nodes share a distance, so a
        # bucket dict keyed by distance, with a heap over the distinct
        # distances, beats a heap entry per relaxation. Sample the weights
        # strided across the map (C-level slice + max) to decide.
        step = (m >> 6) or 1
        small_weights = m and max(nums[i + 2:end:3 * step]) <= 512
        i = end
        dist = [1 << 62] * n
        for h in hubs:
            dist[h] = 0
        count = 0
        total = 0
        if small_weights:
            buckets = {0: hubs}
            heap = [0]
            while heap and count < n:
                d = pop(heap)
                for u in buckets.pop(d):
                    if d != dist[u]:
                        continue
                    count += 1
                    total += d
                    if count == n:
                        break
                    for e in adj[u]:
                        v = e & 8191
                        nd = d + (e >> 13)
                        if nd < dist[v]:
                            dist[v] = nd
                            b = buckets.get(nd)
                            if b is None:
                                buckets[nd] = [v]
                                push(heap, nd)
                            else:
                                b.append(v)
        else:
            heap = sorted(hubs)
            while heap:
                entry = pop(heap)
                u = entry & 8191
                d = entry >> 13
                if d != dist[u]:
                    continue
                count += 1
                total += d
                if count == n:
                    break
                for e in adj[u]:
                    v = e & 8191
                    nd = d + (e >> 13)
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, (nd << 13) | v)
        out.append(f"{count} {total}")
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    result = solve(data)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write(result)


if __name__ == "__main__":
    main()
