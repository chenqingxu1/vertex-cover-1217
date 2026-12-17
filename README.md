# Minimum Vertex Cover: Fast Exact Graph Kernel

[![make.fun](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/chenqingxu1/vertex-cover-1217/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/chenqingxu1/vertex-cover-1217/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

Bounty: https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd

`main.py` (Python 3, standard library only, no network) computes the
exact minimum vertex cover size for a batch of up to 64 undirected
graphs with at most 40 vertices each. Least CPU wins, so the solver is
built around bitmask operations and strong pruning rather than
enumeration.

## I/O

- Stdin mode (the public sample): read `T`, then per graph `N M`
  followed by `M` lines `u v`; print one integer per graph.
- Judged mode (no stdin data): every `/input/<id>.in` is solved and
  written to `/output/<id>.out` in the same format.

Public sample input gives `3`, `3`, `2` (a 5-cycle, a K4, a 4-vertex
path).

## Method

1. **Component split.** Isolated vertices never belong to a cover, and
   disconnected components are solved independently and summed.
2. **Bipartite components** are finished in polynomial time: by
   Kőnig's theorem the minimum cover size equals the maximum matching
   size, found with augmenting paths.
3. **General components** use the identity
   `min vertex cover = N - max independent set`. The maximum
   independent set is a maximum clique in the complement graph, solved
   exactly by a Tomita-style branch-and-bound: candidates are kept as
   Python integer bitmasks, a greedy colouring of the candidate set
   gives an upper bound per prefix, and branches whose bound cannot
   beat the incumbent are pruned. A greedy clique heuristic seeds the
   incumbent before the search starts.

## Verification (local)

- Public sample: outputs `3 / 3 / 2` as expected.
- 400 random graphs with `n <= 14` across densities 0.1–0.9 agree with
  brute-force enumeration.
- Edge cases: single vertex, empty graph on 40 vertices, 40-vertex
  path (20), complete graph K40 (39).
- Timing: 64 graphs at `n = 40` solve in roughly 0.1–0.2 s total per
  density band (p = 0.1 … 0.9) on a laptop-class CPU.

`test_local.py` reproduces these checks; `sample.txt` is the public
sample.

## License

MIT — see `LICENSE`.
