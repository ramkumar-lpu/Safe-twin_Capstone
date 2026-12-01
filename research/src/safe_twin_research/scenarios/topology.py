"""Dependency topology generation for layered, hotspot, and cyclic families (v0.3 §5)."""

from __future__ import annotations

from typing import Literal

from safe_twin.contracts.environment import PublicDependencyEdge
from safe_twin_research.scenarios.errors import ScenarioGenerationError
from safe_twin_research.scenarios.rng import CounterStream

__all__ = [
    "MAX_TOPOLOGY_NODES",
    "MIN_TOPOLOGY_NODES",
    "RELATION_DEPENDS_ON",
    "TopologyFamily",
    "build_structural_topology_fixture",
    "generate_topology_edges",
    "materialize_dependency_edges",
]

TopologyFamily = Literal["layered", "hotspot", "cyclic"]
RELATION_DEPENDS_ON: str = "depends_on"
MIN_TOPOLOGY_NODES: int = 2
MAX_TOPOLOGY_NODES: int = 50


def build_structural_topology_fixture(
    fixture_kind: Literal["singleton_empty", "pair_empty", "pair_one_edge", "pair_two_cycle"],
) -> tuple[int, list[tuple[int, int]]]:
    """Return explicitly supported structural topology fixtures separate from random generation."""
    if fixture_kind == "singleton_empty":
        return 1, []
    if fixture_kind == "pair_empty":
        return 2, []
    if fixture_kind == "pair_one_edge":
        return 2, [(0, 1)]
    if fixture_kind == "pair_two_cycle":
        return 2, [(0, 1), (1, 0)]
    raise ScenarioGenerationError(f"Unsupported structural fixture kind: {fixture_kind!r}")


def generate_topology_edges(
    *,
    n: int,
    family: TopologyFamily,
    stream: CounterStream,
) -> list[tuple[int, int]]:
    """Generate sorted internal directed edges (i, j) per v0.3 §5."""
    if type(n) is not int or not (MIN_TOPOLOGY_NODES <= n <= MAX_TOPOLOGY_NODES):
        raise ScenarioGenerationError(
            f"Random topology requires exact int n in "
            f"[{MIN_TOPOLOGY_NODES}, {MAX_TOPOLOGY_NODES}], got {n!r}"
        )
    if family not in ("layered", "hotspot", "cyclic"):
        raise ScenarioGenerationError(f"Unsupported topology family: {family!r}")

    in_degree = [0] * n
    edges: set[tuple[int, int]] = set()

    for i in range(n - 1):
        primary_gate = stream.randbelow(4)
        if primary_gate == 0:
            continue

        candidates = list(range(i + 1, n))
        if family == "hotspot":
            weights = [1 + in_degree[j] for j in candidates]
            j = stream.weighted(candidates, weights)
        else:
            j = stream.choose(candidates)

        edges.add((i, j))
        in_degree[j] += 1

        remaining = [k for k in candidates if k != j]
        if remaining:
            opt_gate = stream.randbelow(10)
            if opt_gate < 3:
                if family == "hotspot":
                    opt_weights = [1 + in_degree[k] for k in remaining]
                    j2 = stream.weighted(remaining, opt_weights)
                else:
                    j2 = stream.choose(remaining)
                edges.add((i, j2))
                in_degree[j2] += 1

    if family == "cyclic":
        if not edges:
            edges.add((0, 1))
            in_degree[1] += 1
        sorted_pairs = sorted(edges)
        chosen_u, chosen_v = stream.choose(sorted_pairs)
        edges.add((chosen_v, chosen_u))
        in_degree[chosen_u] += 1

    return sorted(edges)


def materialize_dependency_edges(
    internal_edges: list[tuple[int, int]],
    permutation: list[int],
) -> tuple[PublicDependencyEdge, ...]:
    """Map internal edges via permutation to sorted PublicDependencyEdge tuples."""
    mapped = [
        PublicDependencyEdge(
            source_id=f"res-{permutation[src]:04d}",
            target_id=f"res-{permutation[dst]:04d}",
            relation_type=RELATION_DEPENDS_ON,
        )
        for src, dst in internal_edges
    ]
    mapped.sort(key=lambda e: (e.source_id, e.target_id, e.relation_type))
    return tuple(mapped)
