"""Phase 3B-R4 targeted branch-coverage tests for rng.py, generator.py, and topology.py."""

from __future__ import annotations

from pathlib import Path

import pytest

from safe_twin_research.scenarios import (
    CounterStream,
    ScenarioGenerationError,
    authorize_phase_3b_release,
    build_structural_topology_fixture,
    generate_public,
    generate_topology_edges,
)
from safe_twin_research.scenarios.generator import _generate_public_internal


@pytest.mark.unit
def test_r4_rng_invalid_domains_sequences_weights_and_no_word_consumption() -> None:
    """R4: Cover rng.py invalid domain, non-sequence/empty inputs, weight errors, and no draws."""
    for bad_domain in ("", "non-ascii-\xe9", 123):
        with pytest.raises(ScenarioGenerationError, match="ASCII string"):
            CounterStream(seed=42, index=0, domain=bad_domain)  # type: ignore[arg-type]

    stream = CounterStream(seed=42, index=0, domain="size")
    before = stream.counter

    # integer span > 2^64
    with pytest.raises(ScenarioGenerationError, match="exceeds 2\\^64"):
        stream.integer(-1, (1 << 64) - 1)

    # choose invalid sequences & empty sequence
    bad_seqs: tuple[object, ...] = ("abc", b"abc", {1, 2}, [])
    for bad_seq in bad_seqs:
        with pytest.raises(ScenarioGenerationError):
            stream.choose(bad_seq)  # type: ignore[arg-type]

    # weighted invalid items, weights, mismatched lengths, non-positive weights
    with pytest.raises(ScenarioGenerationError, match="non-string Sequence"):
        stream.weighted("abc", (1, 2, 3))
    with pytest.raises(ScenarioGenerationError, match="non-string Sequence"):
        stream.weighted(("a",), "1")  # type: ignore[arg-type]
    with pytest.raises(ScenarioGenerationError, match="equal length"):
        stream.weighted(("a", "b"), (1,))
    with pytest.raises(ScenarioGenerationError, match="must be > 0"):
        stream.weighted(("a",), (0,))

    # shuffle invalid sequences
    for bad_seq in ("abc", {1, 2}):
        with pytest.raises(ScenarioGenerationError, match="non-string Sequence"):
            stream.shuffle(bad_seq)  # type: ignore[arg-type]

    # Verify zero words were consumed by any rejected call
    assert stream.counter == before


@pytest.mark.unit
def test_r4_generator_index_bounds_and_internal_defensive_guard(repo_root: Path) -> None:
    """R4: Cover invalid public indices and internal defensive index guard (arc 119->120)."""
    ctx = authorize_phase_3b_release(repo_root.resolve())
    for bad_idx in (-1, 1000, True):
        with pytest.raises(ScenarioGenerationError, match="out of range"):
            generate_public(ctx, bad_idx)
        with pytest.raises(ScenarioGenerationError, match="out of range"):
            _generate_public_internal(seed=42, index=bad_idx, candidate_count=1000)


@pytest.mark.unit
def test_r4_topology_invalid_family_and_fixture_guards() -> None:
    """R4: Cover unknown topology family and unsupported structural fixture kind."""
    stream = CounterStream(seed=42, index=0, domain="topology")
    with pytest.raises(ScenarioGenerationError, match="Unsupported topology family"):
        generate_topology_edges(n=5, family="mesh", stream=stream)  # type: ignore[arg-type]
    with pytest.raises(ScenarioGenerationError, match="Unsupported structural fixture"):
        build_structural_topology_fixture("unknown_fixture")  # type: ignore[arg-type]
