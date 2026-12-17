#!/usr/bin/env python3
"""Exact minimum vertex cover size for a batch of small graphs.

Reads T graphs (N <= 40) and prints, per graph, the size of a smallest
vertex cover.  Uses the identity

    min vertex cover = N - max independent set

and finds the maximum independent set as a maximum clique in the
complement graph, solved with a bitmask branch-and-bound whose upper
bound is a greedy colouring of the candidate set (Tomita-style MCS).
Standard library only, no network.
"""

import os
import sys


def colour_sort(cands, adj):
    """Greedily colour `cands` in the complement graph.

    Returns (order, bounds): vertices ordered by colour class and, for
    each position, the colour number bounding any clique inside the
    prefix ending there.
    """
    order = []
    bounds = []
    colour = 0
    rest = cands
    while rest:
        colour += 1
        avail = rest
        while avail:
            v = avail & -avail
            avail ^= v
            rest ^= v
            order.append(v.bit_length() - 1)
            bounds.append(colour)
            # Same colour class must be an independent set in the
            # complement graph: drop v's complement-neighbours.
            avail &= ~adj[v.bit_length() - 1]
    return order, bounds


def max_clique_size(n, adj):
    """Exact maximum clique size of the graph given by adjacency masks."""
    if n == 0:
        return 0

    # Greedy lower bound: grow a clique from the highest-degree vertex,
    # always extending with the candidate of largest remaining degree.
    best = 0
    starts = sorted(range(n), key=lambda v: -adj[v].bit_count())[:6]
    for s in starts:
        size = 1
        cand = adj[s]
        while cand:
            # pick candidate with most neighbours inside cand
            pick = -1
            pick_deg = -1
            m = cand
            while m:
                bit = m & -m
                m ^= bit
                v = bit.bit_length() - 1
                d = (adj[v] & cand).bit_count()
                if d > pick_deg:
                    pick_deg = d
                    pick = v
            size += 1
            cand &= adj[pick]
        if size > best:
            best = size
    if best == n:
        return n

    sys.setrecursionlimit(10000)

    def expand(size, cands):
        nonlocal best
        order, bounds = colour_sort(cands, adj)
        # Walk from the largest colour bound down; once the bound can
        # no longer beat `best`, every earlier vertex is pruned too.
        remaining = cands
        for i in range(len(order) - 1, -1, -1):
            if size + bounds[i] <= best:
                return
            v = order[i]
            new_cands = remaining & adj[v]
            if new_cands:
                expand(size + 1, new_cands)
            elif size + 1 > best:
                best = size + 1
            remaining &= ~(1 << v)

    expand(0, (1 << n) - 1)
    return best


def bipartite_cover(adj, verts, colour):
    """Kőnig: in a bipartite graph, min cover size = max matching size."""
    match_r = {}

    def augment(u, seen):
        m = adj[u]
        while m:
            bit = m & -m
            m ^= bit
            v = bit.bit_length() - 1
            if v in seen:
                continue
            seen.add(v)
            if v not in match_r or augment(match_r[v], seen):
                match_r[v] = u
                return True
        return False

    total = 0
    for u in verts:
        if colour[u] == 0 and augment(u, set()):
            total += 1
    return total


def cover_size(n, edges):
    """Minimum vertex cover size of one graph, summed over components."""
    if n == 0 or not edges:
        return 0
    adj = [0] * n  # original adjacency
    for u, v in edges:
        if u == v or not (0 <= u < n and 0 <= v < n):
            continue
        adj[u] |= 1 << v
        adj[v] |= 1 << u

    seen = 0
    total = 0
    for start in range(n):
        if (seen >> start) & 1 or adj[start] == 0:
            seen |= 1 << start
            continue
        # Collect one connected component, 2-colouring as we go.
        verts = []
        colour = {start: 0}
        stack = [start]
        seen |= 1 << start
        bipartite = True
        while stack:
            u = stack.pop()
            verts.append(u)
            m = adj[u]
            while m:
                bit = m & -m
                m ^= bit
                v = bit.bit_length() - 1
                if v not in colour:
                    colour[v] = colour[u] ^ 1
                    seen |= bit
                    stack.append(v)
                elif colour[v] == colour[u]:
                    bipartite = False
        if bipartite:
            total += bipartite_cover(adj, verts, colour)
            continue
        # Relabel the component 0..k-1 and solve its complement clique.
        index = {v: i for i, v in enumerate(verts)}
        k = len(verts)
        full = (1 << k) - 1
        comp = []
        for v in verts:
            mask = 0
            m = adj[v]
            while m:
                bit = m & -m
                m ^= bit
                mask |= 1 << index[bit.bit_length() - 1]
            comp.append(full & ~mask & ~(1 << index[v]))
        total += k - max_clique_size(k, comp)
    return total


def solve_text(data):
    """Solve one batch: first integer T, then T graphs. Returns text."""
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 0
    t = nums[pos]
    pos += 1
    out = []
    for _ in range(t):
        if pos + 1 >= len(nums):
            break
        n = nums[pos]
        m = nums[pos + 1]
        pos += 2
        edges = []
        for _ in range(m):
            if pos + 1 >= len(nums):
                break
            edges.append((nums[pos], nums[pos + 1]))
            pos += 2
        out.append(str(cover_size(n, edges)))
    return "\n".join(out) + ("\n" if out else "")


def main():
    try:
        data = sys.stdin.buffer.read()
    except (ValueError, OSError, AttributeError):
        data = b""  # judged mode runs with stdin closed (stdin is None)
    if data.strip():
        sys.stdout.write(solve_text(data))
        return
    # Judged mode: every /input/<id>.in -> /output/<id>.out
    in_dir = "/input"
    out_dir = "/output"
    if os.path.isdir(in_dir):
        os.makedirs(out_dir, exist_ok=True)
        for name in sorted(os.listdir(in_dir)):
            if not name.endswith(".in"):
                continue
            with open(os.path.join(in_dir, name), "rb") as fh:
                result = solve_text(fh.read())
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
                fh.write(result)


if __name__ == "__main__":
    main()
