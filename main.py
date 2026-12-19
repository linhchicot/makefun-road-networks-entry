"""32 Road Networks: fastest Python shortest paths (make.fun entry).

Reads one test file (T weighted directed maps) from the only .in file in
$MAKEFUN_INPUT_DIR (fallback /input) and writes one "reachable sum" line
per map to the matching .out file in $MAKEFUN_OUTPUT_DIR (fallback
/output). If no input file is present, falls back to stdin -> stdout so
the public sample check also works.

Algorithm: multi-source Dijkstra with a binary heap per map.
Speed tricks, all within the brief's bounds (N <= 5000 < 2^13,
w <= 10^6 < 2^20):
  * whole input parsed in one C-level map(int, data.split()) pass;
  * each road packed into one int (v << 20) | w in the adjacency lists;
  * each heap entry packed into one int (dist << 13) | node;
  * all-zero-weight maps answered by plain BFS/DFS reachability.
"""

import heapq
import os
import sys


def solve(data):
    it = list(map(int, data.split()))
    if not it:
        return ""
    idx = 1
    out = []
    heappop = heapq.heappop
    heappush = heapq.heappush
    for _ in range(it[0]):
        n = it[idx]
        m = it[idx + 1]
        s = it[idx + 2]
        idx += 3
        hubs = it[idx:idx + s]
        idx += s
        adj = [[] for _ in range(n)]
        maxw = 0
        for _ in range(m):
            u = it[idx]
            v = it[idx + 1]
            w = it[idx + 2]
            idx += 3
            if u != v:
                adj[u].append((v << 20) | w)
            if w > maxw:
                maxw = w
        if maxw == 0:
            seen = bytearray(n)
            queue = []
            for h in hubs:
                if not seen[h]:
                    seen[h] = 1
                    queue.append(h)
            head = 0
            while head < len(queue):
                u = queue[head]
                head += 1
                for e in adj[u]:
                    v = e >> 20
                    if not seen[v]:
                        seen[v] = 1
                        queue.append(v)
            out.append("%d 0" % len(queue))
            continue
        dist = [10 ** 18] * n
        heap = []
        for h in hubs:
            if dist[h]:
                dist[h] = 0
                heap.append(h)
        heapq.heapify(heap)
        cnt = 0
        total = 0
        # Local bindings for the hot loop: attribute/global lookups and
        # repeated list indexing are the main cost left after packing.
        dist_local = dist
        adj_local = adj
        while heap:
            code = heappop(heap)
            u = code & 8191
            d = code >> 13
            if d != dist_local[u]:
                continue
            cnt += 1
            total += d
            for e in adj_local[u]:
                v = e >> 20
                nd = d + (e & 1048575)
                if nd < dist[v]:
                    dist[v] = nd
                    heappush(heap, (nd << 13) | v)
        out.append("%d %d" % (cnt, total))
    return "\n".join(out) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    name = None
    try:
        for entry in os.listdir(in_dir):
            if entry.endswith(".in"):
                name = entry
                break
    except OSError:
        name = None
    if name is None:
        sys.stdout.write(solve(sys.stdin.buffer.read()))
        return
    with open(os.path.join(in_dir, name), "rb") as f:
        result = solve(f.read())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write(result)


if __name__ == "__main__":
    main()
