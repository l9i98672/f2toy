#!/usr/bin/env python3
"""Exhaustive n = 8 research tool for the price-family minimum edge count.

Question: over all simple graphs on 8 vertices, what is the smallest number
of edges for which two non-isomorphic graphs have *both* the same
``induced_price_multiset`` and the same ``connected_price_multiset`` (unit
edge prices)?  The answer computed here is 11, and at 11 edges the pair from
``PRICE_FAMILY_EXHAUSTIVE.md`` is the unique such pair.

Method
------
1. Generate: take every 7-vertex graph of ``networkx.graph_atlas_g()``
   (1044 graphs), add vertex 7 and each of its 2**7 neighbourhoods
   (133632 candidates).  Every 8-vertex graph occurs: delete any vertex.
2. Deduplicate exactly: bucket by (edge count, Weisfeiler-Lehman hash of
   depth 4), then compare a candidate only with the bucket's current
   representatives using ``networkx.is_isomorphic`` (VF2).  WL is an
   isomorphism invariant, so two isomorphic graphs always share a bucket;
   VF2 is exact, so no two non-isomorphic graphs are merged.  The result
   must be 12346 graphs (A000088(8)) and 11117 connected ones (A001349(8)).
3. Invariants: for unit edge prices the induced price of a vertex subset S
   is its number of internal edges.  ``induced_price_multiset`` is the sorted
   list of those counts over all 2**8 = 256 subsets; the connected one keeps
   only the subsets that are nonempty and connected.  This is computed with
   bitmasks (edge counts by subset DP, connectivity by bit-BFS).
4. Cross-check: rebuild every graph as a ``TensorGraph`` with vertex i at
   (i, 0) and bits = 1 / |i - j| (so distance * bits = 1), evaluate the real
   ``f2toy.price_profile.induced_price_multiset`` and
   ``connected_price_multiset`` (rounded to 9 decimals), and require exact
   equality with the bitmask values for all 12346 graphs.
5. Summarise collisions per edge count m: number of distinct multisets,
   number of colliding unordered pairs, number of non-singleton buckets.
   The script asserts that there is no joint collision for m <= 10, exactly
   one at m = 11, and that this pair is isomorphic to the documented witness.

Requires networkx (research-only dependency, installed in the temporary
directory %TEMP%/f2toy-networkx-research for the 2026-12-19 run; try a normal
import first, then that fallback).  No network access is used.

Usage (from the repository root)::

    python PRICE_FAMILY_RESEARCH_TOOL.py
    python PRICE_FAMILY_RESEARCH_TOOL.py --skip-f2toy-crosscheck

The output is deterministic markdown-ish text with all counts needed by
``PRICE_FAMILY_MIN_EDGES.md``.  Exit code 0 means every check passed.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import sys
import tempfile
import time
import warnings
from collections import Counter, defaultdict
from typing import NamedTuple

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

N = 8
ATLAS_TOTAL_EXPECTED = 1253
ATLAS7_EXPECTED = 1044
CANDIDATES_EXPECTED = ATLAS7_EXPECTED * (1 << (N - 1))  # 133632
UNIQUE_EXPECTED = 12346  # A000088(8), all unlabeled simple graphs
CONNECTED_EXPECTED = 11117  # A001349(8), connected unlabeled simple graphs
WL_ITERATIONS = 4

# The 11-edge pair from PRICE_FAMILY_EXHAUSTIVE.md (vertices 0..7).
WITNESS_A = (
    (0, 1), (0, 3), (0, 5), (0, 6), (1, 3), (1, 4), (2, 6), (2, 7),
    (3, 5), (3, 7), (6, 7),
)
WITNESS_B = (
    (0, 4), (1, 2), (1, 3), (1, 5), (1, 6), (2, 5), (3, 6), (3, 7),
    (4, 5), (4, 6), (6, 7),
)


class Row(NamedTuple):
    """One unlabeled graph and its two unit-price multisets (as integers)."""

    edges: tuple[tuple[int, int], ...]
    m: int
    is_connected: bool
    induced: tuple[int, ...]
    connected_ms: tuple[int, ...]


def import_networkx():
    """Import networkx, falling back to the temporary research directory."""
    try:
        import networkx as nx
    except ImportError:
        research = os.path.join(tempfile.gettempdir(), "f2toy-networkx-research")
        if os.path.isdir(research) and research not in sys.path:
            sys.path.insert(0, research)
        import networkx as nx
    return nx


def enumerate_n8(nx):
    """Return all 8-vertex unlabeled graphs exactly once, plus statistics."""
    t0 = time.time()
    atlas = nx.graph_atlas_g()
    atlas7 = [g for g in atlas if g.number_of_nodes() == 7]
    assert len(atlas) == ATLAS_TOTAL_EXPECTED, len(atlas)
    assert len(atlas7) == ATLAS7_EXPECTED, len(atlas7)

    buckets: dict[tuple[int, str], list] = defaultdict(list)
    reps = []
    candidates = 0
    with warnings.catch_warnings():
        # networkx 3.7 warns that hashes without node attributes changed in
        # 3.5; irrelevant here, the hash is only used as an invariant bucket.
        warnings.simplefilter("ignore")
        for g in atlas7:
            base_edges = list(g.edges())
            for mask in range(1 << (N - 1)):
                h = nx.Graph()
                h.add_nodes_from(range(N))
                h.add_edges_from(base_edges)
                for i in range(N - 1):
                    if (mask >> i) & 1:
                        h.add_edge(N - 1, i)
                candidates += 1
                key = (
                    h.number_of_edges(),
                    nx.weisfeiler_lehman_graph_hash(h, iterations=WL_ITERATIONS),
                )
                for rep in buckets[key]:
                    if nx.is_isomorphic(h, rep):
                        break
                else:
                    buckets[key].append(h)
                    reps.append(h)

        wl_lines = sorted(
            f"{h.number_of_edges()} "
            f"{nx.weisfeiler_lehman_graph_hash(h, iterations=WL_ITERATIONS)}"
            for h in reps
        )
    fingerprint = hashlib.sha256("\n".join(wl_lines).encode("ascii")).hexdigest()
    stats = {
        "atlas_total": len(atlas),
        "atlas7": len(atlas7),
        "candidates": candidates,
        "unique": len(reps),
        "fingerprint": fingerprint,
        "seconds": time.time() - t0,
    }
    assert candidates == CANDIDATES_EXPECTED, candidates
    assert len(reps) == UNIQUE_EXPECTED, len(reps)
    return reps, stats


def bitmask_invariants(edges, n=N):
    """Unit-price invariants of a simple graph, as sorted integer tuples.

    Returns ``(induced, connected, is_connected)``.  ``induced`` has 2**n
    entries (internal edge count of every subset, including the empty set);
    ``connected`` has one entry per nonempty connected subset.  Equivalent
    to the float multisets of ``f2toy.price_profile`` rounded to 9 decimals.
    """
    adjacency = [0] * n
    for u, v in edges:
        if u == v or not (0 <= u < n and 0 <= v < n):
            raise ValueError(f"not a simple graph on 0..{n - 1}: {(u, v)}")
        adjacency[u] |= 1 << v
        adjacency[v] |= 1 << u

    size = 1 << n
    edge_counts = [0] * size
    for mask in range(1, size):
        low = mask & -mask
        v = low.bit_length() - 1
        rest = mask ^ low
        edge_counts[mask] = edge_counts[rest] + (adjacency[v] & rest).bit_count()
    induced = tuple(sorted(edge_counts))

    connected_values = []
    is_connected = False
    for mask in range(1, size):
        reached = mask & -mask
        frontier = reached
        while frontier:
            low = frontier & -frontier
            frontier ^= low
            v = low.bit_length() - 1
            new = adjacency[v] & mask & ~reached
            reached |= new
            frontier |= new
        if reached == mask:
            connected_values.append(edge_counts[mask])
            if mask == size - 1:
                is_connected = True
    return induced, tuple(sorted(connected_values)), is_connected


def build_rows(reps):
    """Compute (edges, m, connectivity, induced, connected) for every graph."""
    rows = []
    for h in reps:
        edges = tuple(sorted((min(u, v), max(u, v)) for u, v in h.edges()))
        induced, connected_ms, is_connected = bitmask_invariants(edges)
        rows.append(Row(edges, len(edges), is_connected, induced, connected_ms))
    return rows


def tensor_graph(edges, n=N):
    """Realize a unit-price simple graph as a f2toy TensorGraph."""
    from f2toy import SharedIndex, TensorGraph

    layout = {f"v{i}": (float(i), 0.0) for i in range(n)}
    indices = {
        f"e{k}": SharedIndex(
            (f"v{u}", f"v{v}"), bits=1.0 / abs(u - v)
        )
        for k, (u, v) in enumerate(edges)
    }
    return TensorGraph(layout, indices)


def f2toy_crosscheck(rows):
    """Compare every direct multiset with the real f2toy functions."""
    from f2toy.price_profile import (
        connected_price_multiset,
        induced_price_multiset,
    )

    mismatches = []
    for row in rows:
        graph = tensor_graph(row.edges)
        got_induced = tuple(
            round(x, 9) for x in induced_price_multiset(graph)
        )
        got_connected = tuple(
            round(x, 9) for x in connected_price_multiset(graph)
        )
        want_induced = tuple(float(x) for x in row.induced)
        want_connected = tuple(float(x) for x in row.connected_ms)
        if got_induced != want_induced or got_connected != want_connected:
            mismatches.append(row.edges)
    return mismatches


def bucket_stats(keys):
    """Distinct buckets, colliding unordered pairs, non-singleton buckets."""
    sizes = list(Counter(keys).values())
    return {
        "distinct": len(sizes),
        "pairs": sum(s * (s - 1) // 2 for s in sizes),
        "groups": sum(1 for s in sizes if s >= 2),
        "largest": max(sizes) if sizes else 0,
    }


def summarize(rows):
    """Per-edge-count collision statistics for a list of rows."""
    by_m = defaultdict(list)
    for row in rows:
        by_m[row.m].append(row)
    out = {}
    for m in sorted(by_m):
        bucket = by_m[m]
        out[m] = {
            "graphs": len(bucket),
            "connected": sum(1 for r in bucket if r.is_connected),
            "induced": bucket_stats([r.induced for r in bucket]),
            "connected_family": bucket_stats([r.connected_ms for r in bucket]),
            "joint": bucket_stats(
                [(r.induced, r.connected_ms) for r in bucket]
            ),
        }
    return out


def print_table(title, stats):
    """Print one markdown table of per-m statistics."""
    print()
    print(title)
    print()
    print(
        "| m | graphs | connected | induced distinct | induced pairs "
        "| induced groups | connected distinct | connected pairs "
        "| connected groups | joint distinct | joint pairs | joint groups |"
    )
    print("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for m, s in stats.items():
        i, c, j = s["induced"], s["connected_family"], s["joint"]
        print(
            f"| {m} | {s['graphs']} | {s['connected']} "
            f"| {i['distinct']} | {i['pairs']} | {i['groups']} "
            f"| {c['distinct']} | {c['pairs']} | {c['groups']} "
            f"| {j['distinct']} | {j['pairs']} | {j['groups']} |"
        )


def nx_graph(nx, edges, n):
    graph = nx.Graph()
    graph.add_nodes_from(range(n))
    graph.add_edges_from(edges)
    return graph


def verify_witness(nx, rows, all_stats, connected_stats):
    """Check the documented witness and the minimality assertions."""
    a = nx_graph(nx, WITNESS_A, N)
    b = nx_graph(nx, WITNESS_B, N)
    assert len(WITNESS_A) == len(WITNESS_B) == 11
    assert nx.is_connected(a) and nx.is_connected(b)
    assert not nx.is_isomorphic(a, b)

    ia, ca, conn_a = bitmask_invariants(WITNESS_A)
    ib, cb, conn_b = bitmask_invariants(WITNESS_B)
    assert conn_a and conn_b
    assert ia == ib and ca == cb
    assert len(ia) == 256 and len(ca) == 113
    histogram = Counter(ia)

    # No joint collision below 11 edges, on all 8-vertex graphs.
    for m in range(0, 11):
        assert all_stats[m]["joint"]["pairs"] == 0, (m, all_stats[m]["joint"])
    assert all_stats[11]["joint"]["pairs"] == 1, all_stats[11]["joint"]
    # Same on the connected-only table for m = 7..10.
    for m in range(7, 11):
        assert connected_stats[m]["joint"]["pairs"] == 0, (
            m, connected_stats[m]["joint"]
        )
    assert connected_stats[11]["joint"]["pairs"] == 1

    # The unique joint-collision bucket at m = 11 is exactly the witness pair.
    joint11 = defaultdict(list)
    for row in rows:
        if row.m == 11:
            joint11[(row.induced, row.connected_ms)].append(row)
    colliding = [bucket for bucket in joint11.values() if len(bucket) > 1]
    assert len(colliding) == 1 and len(colliding[0]) == 2
    first, second = (nx_graph(nx, row.edges, N) for row in colliding[0])
    matched = (
        nx.is_isomorphic(first, a) and nx.is_isomorphic(second, b)
    ) or (
        nx.is_isomorphic(first, b) and nx.is_isomorphic(second, a)
    )
    assert matched

    print()
    print("Witness check (PRICE_FAMILY_EXHAUSTIVE.md pair A/B):")
    print(f"  edges per graph: {len(WITNESS_A)} and {len(WITNESS_B)}; "
          f"connected: {conn_a} and {conn_b}; isomorphic: False")
    print(f"  induced multisets equal: True ({len(ia)} entries); "
          f"connected multisets equal: True ({len(ca)} entries)")
    print("  induced value histogram (both): "
          + " ".join(f"{v}^{histogram[v]}" for v in sorted(histogram)))
    print("  unique joint-collision bucket at m=11 is this pair: True")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=(
            "Exhaustive n=8 price-family minimum-edge-count research tool"
        )
    )
    parser.add_argument(
        "--skip-f2toy-crosscheck",
        action="store_true",
        help=(
            "skip rebuilding all 12346 graphs as f2toy TensorGraphs "
            "(the direct bitmask invariants are still computed)"
        ),
    )
    args = parser.parse_args(argv)

    nx = import_networkx()
    print("== n=8 exhaustive price-family research ==")
    print(f"python: {sys.version.split()[0]}; networkx: {nx.__version__}")
    print("unit edge prices: induced price of S = number of edges inside S")

    reps, enum_stats = enumerate_n8(nx)
    print(
        f"atlas: {enum_stats['atlas_total']} graphs total, "
        f"{enum_stats['atlas7']} with exactly 7 vertices"
    )
    print(
        f"candidates (atlas7 x 2^7): {enum_stats['candidates']} "
        f"(expected {CANDIDATES_EXPECTED})"
    )
    print(
        f"unique unlabeled n=8 graphs: {enum_stats['unique']} "
        f"(expected {UNIQUE_EXPECTED})"
    )
    print(f"enumeration time: {enum_stats['seconds']:.2f} s")
    print(f"WL fingerprint (sha256): {enum_stats['fingerprint']}")

    rows = build_rows(reps)
    connected_rows = [r for r in rows if r.is_connected]
    print(f"connected n=8 graphs: {len(connected_rows)} "
          f"(expected {CONNECTED_EXPECTED})")
    assert len(connected_rows) == CONNECTED_EXPECTED, len(connected_rows)

    all_stats = summarize(rows)
    connected_stats = summarize(connected_rows)
    assert sum(s["graphs"] for s in all_stats.values()) == len(rows)
    assert sum(s["graphs"] for s in connected_stats.values()) == len(
        connected_rows
    )
    # Complement is a bijection on all n=8 unlabeled graphs: m <-> 28 - m.
    for m in range(29):
        assert all_stats[m]["graphs"] == all_stats[28 - m]["graphs"], m

    if args.skip_f2toy_crosscheck:
        print("f2toy cross-check: SKIPPED")
    else:
        t0 = time.time()
        mismatches = f2toy_crosscheck(rows)
        print(
            f"f2toy cross-check: {len(rows)} graphs, "
            f"{len(mismatches)} mismatches, {time.time() - t0:.2f} s"
        )
        assert not mismatches, mismatches[:3]

    print_table("Table 1. All 12346 n=8 graphs by edge count m", all_stats)
    print_table(
        "Table 2. Connected n=8 graphs by edge count m", connected_stats
    )
    verify_witness(nx, rows, all_stats, connected_stats)

    print()
    print("Summary:")
    print("  - all n=8 graphs: no joint (induced, connected) collision for "
          "m <= 10; the first is at m = 11 (exactly 1 colliding pair).")
    print("  - connected n=8 graphs: m=7 (23 trees), m=8 (89 graphs): no "
          "collision in either family.")
    print("  - connected m=9 (236 graphs): induced collisions only "
          f"({connected_stats[9]['induced']['pairs']} pairs); "
          "connected/joint collisions 0.")
    print("  - connected m=10 (486 graphs): induced collisions only "
          f"({connected_stats[10]['induced']['pairs']} pairs); "
          "connected/joint collisions 0.")
    print("  - connected m=11 (814 graphs): "
          f"{connected_stats[11]['joint']['pairs']} joint pair; "
          "it is the unique pair at this edge count.")
    print("  - all checks passed: minimal edge count on n=8 is 11.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
