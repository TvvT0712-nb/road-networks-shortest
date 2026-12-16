import os, random, subprocess, sys, tempfile, heapq

HERE = os.path.dirname(os.path.abspath(__file__))

def reference(maps):
    out = []
    for n, hubs, edges in maps:
        adj = [[] for _ in range(n)]
        for u, v, w in edges:
            adj[u].append((v, w))
        dist = [None] * n
        pq = []
        for h in hubs:
            dist[h] = 0
            heapq.heappush(pq, (0, h))
        while pq:
            d, u = heapq.heappop(pq)
            if d != dist[u]:
                continue
            for v, w in adj[u]:
                nd = d + w
                if dist[v] is None or nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(pq, (nd, v))
        reach = [d for d in dist if d is not None]
        out.append(f"{len(reach)} {sum(reach)}")
    return "\n".join(out) + "\n"

def encode(maps):
    lines = [str(len(maps))]
    for n, hubs, edges in maps:
        lines.append(f"{n} {len(edges)} {len(hubs)}")
        lines.append(" ".join(map(str, hubs)))
        lines += [f"{u} {v} {w}" for u, v, w in edges]
    return "\n".join(lines) + "\n"

def run(maps):
    with tempfile.TemporaryDirectory() as td:
        inp, outp = os.path.join(td, "in"), os.path.join(td, "out")
        os.mkdir(inp); os.mkdir(outp)
        with open(os.path.join(inp, "case.in"), "w") as f:
            f.write(encode(maps))
        env = dict(os.environ, MAKEFUN_INPUT_DIR=inp, MAKEFUN_OUTPUT_DIR=outp)
        subprocess.run([sys.executable, "-P", "-s", os.path.join(HERE, "main.py")],
                       env=env, check=True, timeout=30)
        with open(os.path.join(outp, "case.out")) as f:
            return f.read()

def test_cases():
    cases = [
        [(5, [0, 3], [(0,1,4),(1,2,2),(3,2,1),(2,4,5),(0,4,10),(3,1,10)])],
        [(1, [0], [])],
        [(8, [2, 5, 7], [])],
        [(4, [0], [(0,0,0),(1,1,5),(2,2,0),(3,3,9)])],          # self loops
        [(4, [0], [(0,1,0),(1,2,0),(2,3,0),(0,3,5)])],          # zero weights
        [(3, [0], [(0,1,1000000),(1,2,1000000),(0,2,1000000)])], # parallel-ish / large
        [(3, [0], [(0,1,9),(0,1,3),(0,1,7),(1,2,1)])],          # parallel edges
        [(6, [0], [(1,2,1),(2,3,1)])],                          # hub isolated, unreachable
        [(10, list(range(10)), [(i, (i+1) % 10, 5) for i in range(10)])],  # all hubs
        # long chain, distance > 2^32
        [(5000, [0], [(i, i+1, 1000000) for i in range(4999)])],
        # directed: reverse edge must not be usable
        [(3, [2], [(0,1,1),(1,2,1)])],
    ]
    # dense parallel roads (dedup branch: m > 3*n*n), small weights (bucket branch)
    rng0 = random.Random(1)
    cases.append([(20, [0], [(rng0.randrange(20), rng0.randrange(20), rng0.randint(0, 5))
                              for _ in range(5000)])])
    # sampled weights misleading both ways: queue choice must stay exact
    cases.append([(50, [0], [(i % 50, (i + 1) % 50, 1) for i in range(200)] +
                             [(rng0.randrange(50), rng0.randrange(50), 1000000) for _ in range(200)])])
    cases.append([(50, [0], [(rng0.randrange(50), rng0.randrange(50), 1000000) for _ in range(200)] +
                             [(i % 50, (i + 1) % 50, 0) for i in range(200)])])
    rng = random.Random(42)
    for trial in range(30):
        maps = []
        for _ in range(rng.randint(1, 6)):
            n = rng.randint(1, 60)
            hubs = rng.sample(range(n), rng.randint(1, min(10, n)))
            edges = [(rng.randrange(n), rng.randrange(n),
                      rng.choice([0, 1, 2, 5, 100, 1000000])) for _ in range(rng.randint(0, 300))]
            maps.append((n, hubs, edges))
        cases.append(maps)
    for maps in cases:
        got, want = run(maps), reference(maps)
        assert got == want, f"{maps}\ngot {got!r} want {want!r}"
    print("all ok", len(cases))

if __name__ == "__main__":
    test_cases()
