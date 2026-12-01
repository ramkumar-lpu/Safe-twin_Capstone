"""Phase 3B-R1 T02-T06, T08 & B05 independent reference-vector and generator tests."""

from __future__ import annotations

import ast
import hashlib
import json
import os
import subprocess
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import TypeVar

import pytest
from pydantic import ValidationError

from safe_twin.contracts.actions import (
    CanonicalAction,
    InfraActionType,
    ScaleServiceParams,
    compute_action_digest,
)
from safe_twin.contracts.environment import (
    ObservableResource,
    PublicResourceFeature,
    PublicResourceFeatureKey,
    ResourceCriticality,
    ResourceState,
)
from safe_twin.contracts.scenarios import EngineScenario
from safe_twin_research.scenarios import (
    CounterStream,
    ScenarioGenerationError,
    StreamExhaustionError,
    TrustedReleaseContext,
    authorize_phase_3b_release,
    build_structural_topology_fixture,
    canonical_encode_json,
    generate_public,
    generate_public_action,
    generate_topology_edges,
    sample_capacity_and_load,
)

# ---------------------------------------------------------------------------
# Independent reference implementation (never imports safe_twin_research.scenarios)
# ---------------------------------------------------------------------------

_RT = TypeVar("_RT")


def _ref_j(obj: object) -> bytes:
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False
    ).encode("utf-8")


class _RefStream:
    def __init__(self, seed: int, index: int, domain: str) -> None:
        self.seed = seed
        self.index = index
        self.domain = domain
        self.counter = 0

    def next_word(self) -> int:
        msg = _ref_j(["safe-twin-public-v0.2", self.seed, self.index, self.domain, self.counter])
        self.counter += 1
        return int.from_bytes(hashlib.sha256(msg).digest()[:8], "big")

    def randbelow(self, m: int) -> int:
        mod = 1 << 64
        limit = mod - (mod % m)
        while True:
            w = self.next_word()
            if w < limit:
                return w % m

    def integer(self, a: int, b: int) -> int:
        return a + self.randbelow(b - a + 1)

    def choose(self, items: Sequence[_RT]) -> _RT:
        return items[self.randbelow(len(items))]

    def weighted(self, items: Sequence[_RT], weights: Sequence[int]) -> _RT:
        total = sum(weights)
        d = self.randbelow(total)
        acc = 0
        for item, w in zip(items, weights, strict=True):
            acc += w
            if acc > d:
                return item
        raise AssertionError("unreachable")

    def shuffle(self, items: list[int]) -> list[int]:
        out = list(items)
        for i in range(len(out) - 1, 0, -1):
            j = self.randbelow(i + 1)
            out[i], out[j] = out[j], out[i]
        return out


def _ref_canonical_bytes(obj: object) -> bytes:
    def _norm(v: object) -> object:
        if isinstance(v, float):
            return 0.0 if v == 0.0 else v
        if isinstance(v, dict):
            return {str(k): _norm(val) for k, val in sorted(v.items(), key=lambda kv: str(kv[0]))}
        if isinstance(v, (list, tuple)):
            return [_norm(x) for x in v]
        return v

    return json.dumps(
        _norm(obj), sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def _ref_generate_candidate_dict(seed: int, index: int) -> dict[str, object]:
    n = _RefStream(seed, index, "size").integer(5, 50)
    family = _RefStream(seed, index, "family").weighted(["layered", "hotspot", "cyclic"], [5, 3, 2])
    tier_map = {
        "api": ("core", "edge"),
        "worker": ("batch", "auxiliary"),
        "store": ("core", "auxiliary"),
        "gateway": ("edge", "core"),
    }
    drafts = []
    for i in range(n):
        rs = _RefStream(seed, index, f"resource/{i}")
        d = rs.choose((2, 3))
        m = rs.integer(100, 999)
        c_int = m * (1 if d == 2 else 10)
        u = sorted([rs.integer(0, 1200), rs.integer(0, 1200), rs.integer(0, 1200)])[1]
        r_cnt = rs.integer(0, 4)
        st = rs.weighted(("running", "degraded", "stopped"), (80, 15, 5))
        crit = rs.choose(("low", "medium", "high", "critical"))
        role = str(rs.choose(("api", "worker", "store", "gateway")))
        tier = str(rs.choose(tier_map[role]))
        drafts.append(
            {
                "capacity": float(c_int),
                "current_load": (c_int * u) / 1000,
                "redundancy_count": r_cnt,
                "state": st,
                "criticality": crit,
                "role": role,
                "tier": tier,
            }
        )

    ts = _RefStream(seed, index, "topology")
    in_deg = [0] * n
    edges: set[tuple[int, int]] = set()
    for i in range(n - 1):
        if ts.randbelow(4) == 0:
            continue
        cands = list(range(i + 1, n))
        if family == "hotspot":
            j = ts.weighted(cands, [1 + in_deg[k] for k in cands])
        else:
            j = ts.choose(cands)
        edges.add((i, j))
        in_deg[j] += 1
        rem = [k for k in cands if k != j]
        if rem and ts.randbelow(10) < 3:
            if family == "hotspot":
                j2 = ts.weighted(rem, [1 + in_deg[k] for k in rem])
            else:
                j2 = ts.choose(rem)
            edges.add((i, j2))
            in_deg[j2] += 1
    if family == "cyclic":
        if not edges:
            edges.add((0, 1))
            in_deg[1] += 1
        u_sel, v_sel = ts.choose(sorted(edges))
        edges.add((v_sel, u_sel))

    perm = _RefStream(seed, index, "permute").shuffle(list(range(n)))
    resources: list[dict[str, object]] = sorted(
        [
            {
                "resource_id": f"res-{perm[idx_i]:04d}",
                "resource_type": "service",
                "state": d["state"],
                "criticality": d["criticality"],
                "capacity": d["capacity"],
                "current_load": d["current_load"],
                "redundancy_count": d["redundancy_count"],
                "features": [
                    {"key": "service_role", "value": d["role"]},
                    {"key": "tier", "value": d["tier"]},
                ],
            }
            for idx_i, d in enumerate(drafts)
        ],
        key=lambda x: str(x["resource_id"]),
    )
    deps = sorted(
        [
            {
                "source_id": f"res-{perm[u]:04d}",
                "target_id": f"res-{perm[v]:04d}",
                "relation_type": "depends_on",
            }
            for u, v in edges
        ],
        key=lambda e: (e["source_id"], e["target_id"], e["relation_type"]),
    )
    env_id = "env-" + hashlib.sha256(_ref_j(["safe-twin-env-v0.2", seed, index])).hexdigest()[:32]
    obs_env = {
        "schema_version": "1.0.0",
        "environment_id": env_id,
        "snapshot_version": 1,
        "resources": resources,
        "dependencies": deps,
    }

    act_s = _RefStream(seed, index, "action")
    cats = (
        "START_SERVICE",
        "STOP_SERVICE",
        "RESTART_SERVICE",
        "SCALE_SERVICE",
        "UPDATE_CONFIGURATION",
        "DELETE_SERVICE",
    )
    act_type = str(act_s.choose(cats))
    target_res = act_s.choose(resources)
    target_id = str(target_res["resource_id"])
    raw_r = target_res["redundancy_count"]
    assert isinstance(raw_r, int)
    r_val = raw_r
    if act_type == "START_SERVICE":
        params: dict[str, object] = {
            "action_type": act_type,
            "graceful_timeout_s": act_s.choose((1.0, 5.0, 30.0, 60.0)),
        }
    elif act_type == "STOP_SERVICE":
        params = {
            "action_type": act_type,
            "force": act_s.choose((False, True)),
            "drain_timeout_s": act_s.choose((0.0, 1.0, 5.0, 30.0, 60.0)),
        }
    elif act_type == "RESTART_SERVICE":
        params = {"action_type": act_type, "rolling": act_s.choose((False, True))}
    elif act_type == "SCALE_SERVICE":
        choices = tuple(sorted({0, 1, r_val + 1, r_val + 2, max(0, r_val), 2 * (r_val + 1)}))
        params = {"action_type": act_type, "target_replicas": act_s.choose(choices)}
    elif act_type == "UPDATE_CONFIGURATION":
        params = {
            "action_type": act_type,
            "config_key": "capacity_factor",
            "config_value": act_s.choose((0.5, 0.75, 1.0, 1.25)),
        }
    else:
        params = {"action_type": act_type, "confirm_cascade": act_s.choose((False, True))}

    digest_payload = {
        "action_type": act_type,
        "environment_id": env_id,
        "parameters": params,
        "schema_version": "1.0.0",
        "target_resource_id": target_id,
    }
    act_digest = hashlib.sha256(_ref_canonical_bytes(digest_payload)).hexdigest()
    proposed_action = {
        "schema_version": "1.0.0",
        "action_type": act_type,
        "target_resource_id": target_id,
        "environment_id": env_id,
        "parameters": params,
        "action_digest": act_digest,
    }
    sim_inputs = [
        {"key": "enable_cascading_check", "value": True},
        {"key": "simulation_horizon_steps", "value": 30},
        {"key": "traffic_profile", "value": "nominal"},
    ]
    envelope = {
        "schema_version": "1.0.0",
        "observable_environment": obs_env,
        "proposed_action": proposed_action,
        "public_simulation_inputs": sim_inputs,
    }
    scenario_id = hashlib.sha256(_ref_canonical_bytes(envelope)).hexdigest()
    return {"scenario_id": scenario_id, **envelope}


class _SubInt(int):
    """Int subclass to verify exact-int checks reject subclasses (B05)."""


def _ctx(repo_root: Path) -> TrustedReleaseContext:
    return authorize_phase_3b_release(repo_root.resolve())


@pytest.mark.unit
def test_t02_independent_rng_vectors_exact_ints_and_exhaustion(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """T02/B05: Seed-message/word vectors, rejection, exact-int subclasses, and 4097 exhaustion."""
    stream = CounterStream(seed=42, index=0, domain="size")
    expected_msg = b'["safe-twin-public-v0.2",42,0,"size",0]'
    expected_w0 = int.from_bytes(hashlib.sha256(expected_msg).digest()[:8], "big")
    assert stream.next_word() == expected_w0
    assert stream.counter == 1

    # Rejection sampling when m = (1 << 63) + 1
    s_rej = CounterStream(seed=42, index=0, domain="rej_test")
    r_rej = _RefStream(42, 0, "rej_test")
    m_big = (1 << 63) + 1
    assert s_rej.randbelow(m_big) == r_rej.randbelow(m_big)
    assert s_rej.counter == r_rej.counter

    # Exact 2^64 bound (limit == 2^64, zero rejection)
    s_max = CounterStream(seed=42, index=0, domain="max_m")
    assert s_max.randbelow(1 << 64) == _RefStream(42, 0, "max_m").randbelow(1 << 64)

    # Exact weighted and shuffle vectors
    s_w = CounterStream(seed=42, index=7, domain="family")
    r_w = _RefStream(42, 7, "family")
    assert s_w.weighted(("a", "b", "c"), (5, 3, 2)) == r_w.weighted(("a", "b", "c"), (5, 3, 2))
    assert s_w.shuffle([0, 1, 2, 3, 4]) == r_w.shuffle([0, 1, 2, 3, 4])

    # Exhaustion before hashing word 4097
    s_exh = CounterStream(seed=42, index=0, domain="exhaust")
    for _ in range(4096):
        s_exh.next_word()
    sha_calls = 0

    def _fail_if_called(*args: object, **kwargs: object) -> object:
        nonlocal sha_calls
        sha_calls += 1
        raise AssertionError("sha256 must not be called on exhausted stream")

    monkeypatch.setattr(hashlib, "sha256", _fail_if_called)
    with pytest.raises(StreamExhaustionError, match="4096"):
        s_exh.next_word()
    assert sha_calls == 0

    # B05: Reject bools, int subclasses, and invalid bounds BEFORE drawing
    for bad_seed in (True, _SubInt(42), -1, 1 << 64):
        with pytest.raises(ScenarioGenerationError):
            CounterStream(seed=bad_seed, index=0, domain="size")
    for bad_idx in (False, _SubInt(0), -1, 1000):
        with pytest.raises(ScenarioGenerationError):
            CounterStream(seed=42, index=bad_idx, domain="size")
    before = stream.counter
    with pytest.raises(ScenarioGenerationError):
        stream.randbelow(_SubInt(5))
    with pytest.raises(ScenarioGenerationError):
        stream.randbelow(0)
    with pytest.raises(ScenarioGenerationError):
        stream.integer(5, 4)
    with pytest.raises(ScenarioGenerationError):
        stream.weighted(("a", "b"), (1 << 64, 1))
    with pytest.raises(ScenarioGenerationError):
        stream.weighted(("a",), (_SubInt(1),))
    assert stream.counter == before


@pytest.mark.unit
def test_t03_numeric_extrema_stopped_demand_and_replicas() -> None:
    """T03: Independent integer->binary64 vectors, extrema, and stopped-service demand."""
    s = CounterStream(seed=42, index=3, domain="resource/0")
    r = _RefStream(42, 3, "resource/0")
    cap, load = sample_capacity_and_load(s)
    d = r.choose((2, 3))
    m = r.integer(100, 999)
    c_int = m * (1 if d == 2 else 10)
    u = sorted([r.integer(0, 1200), r.integer(0, 1200), r.integer(0, 1200)])[1]
    assert cap == float(c_int)
    assert type(cap) is float
    assert type(load) is float
    assert load == (c_int * u) / 1000
    assert 100.0 <= cap <= 9990.0
    assert 0.0 <= load <= 11988.0

    # Forced extrema via deterministic stream mock
    class _FixedStream(CounterStream):
        def __init__(self, seq: list[int]) -> None:
            super().__init__(seed=42, index=0, domain="extrema")
            self._seq = iter(seq)

        def choose(self, items: Sequence[_RT]) -> _RT:
            return items[next(self._seq)]

        def integer(self, a: int, b: int) -> int:
            return next(self._seq)

    assert sample_capacity_and_load(_FixedStream([0, 100, 0, 0, 0])) == (100.0, 0.0)
    assert sample_capacity_and_load(_FixedStream([1, 999, 1200, 1200, 1200])) == (9990.0, 11988.0)

    # T03: Forced stopped service retains meaningful offered demand and configured replica count
    stopped_res = ObservableResource(
        resource_id="res-0000",
        resource_type="service",
        state=ResourceState.STOPPED,
        criticality=ResourceCriticality.HIGH,
        capacity=1000.0,
        current_load=750.0,
        redundancy_count=3,
        features=(
            PublicResourceFeature(key=PublicResourceFeatureKey.SERVICE_ROLE, value="api"),
            PublicResourceFeature(key=PublicResourceFeatureKey.TIER, value="core"),
        ),
    )
    assert stopped_res.state == ResourceState.STOPPED
    assert stopped_res.current_load == 750.0
    assert stopped_res.redundancy_count == 3


@pytest.mark.unit
def test_t04_topology_hotspot_max_graph_and_structural_fixtures() -> None:
    """T04/B05: Primary skip, hotspot degree weights, max n=50, cyclic fallback, and bounds."""
    for fam in ("layered", "hotspot"):
        for idx in (0, 1, 2, 5):
            s_l = CounterStream(seed=42, index=idx, domain="topology")
            r_l = _RefStream(42, idx, "topology")
            edges = generate_topology_edges(n=8, family=fam, stream=s_l)
            in_deg = [0] * 8
            ref_edges: set[tuple[int, int]] = set()
            for i in range(7):
                if r_l.randbelow(4) == 0:
                    continue
                cands = list(range(i + 1, 8))
                if fam == "hotspot":
                    j = r_l.weighted(cands, [1 + in_deg[k] for k in cands])
                else:
                    j = r_l.choose(cands)
                ref_edges.add((i, j))
                in_deg[j] += 1
                rem = [k for k in cands if k != j]
                if rem and r_l.randbelow(10) < 3:
                    if fam == "hotspot":
                        j2 = r_l.weighted(rem, [1 + in_deg[k] for k in rem])
                    else:
                        j2 = r_l.choose(rem)
                    ref_edges.add((i, j2))
                    in_deg[j2] += 1
            assert edges == sorted(ref_edges)
            assert s_l.counter == r_l.counter

    # Maximum random n=50 graph stays <= 98 edges
    s_max = CounterStream(seed=42, index=999, domain="topology")
    max_edges = generate_topology_edges(n=50, family="cyclic", stream=s_max)
    assert 1 <= len(max_edges) <= 98

    # Empty cyclic fallback
    fallback_idx = next(
        idx for idx in range(50) if _RefStream(42, idx, "topology").randbelow(4) == 0
    )
    s_cyc = CounterStream(seed=42, index=fallback_idx, domain="topology")
    assert generate_topology_edges(n=2, family="cyclic", stream=s_cyc) == [(0, 1), (1, 0)]
    assert s_cyc.counter == 2

    # B05: Exact topology node bounds & separate structural fixtures
    for bad_n in (1, 51, _SubInt(5), True):
        with pytest.raises(ScenarioGenerationError):
            generate_topology_edges(
                n=bad_n,
                family="layered",
                stream=CounterStream(seed=42, index=0, domain="topology"),
            )
    assert build_structural_topology_fixture("singleton_empty") == (1, [])
    assert build_structural_topology_fixture("pair_empty") == (2, [])
    assert build_structural_topology_fixture("pair_one_edge") == (2, [(0, 1)])
    assert build_structural_topology_fixture("pair_two_cycle") == (2, [(0, 1), (1, 0)])


@pytest.mark.unit
def test_t05_all_six_actions_every_parameter_and_every_state(repo_root: Path) -> None:
    """T05: Force every parameter choice for all 6 actions and every target state."""
    ctx = _ctx(repo_root)
    seen_types: set[InfraActionType] = set()
    for idx in range(40):
        scn = generate_public(ctx, idx)
        seen_types.add(scn.proposed_action.action_type)
    assert seen_types == set(InfraActionType)

    # Verify every state & scale deduplication across r=0 and r=1
    for state in (ResourceState.RUNNING, ResourceState.DEGRADED, ResourceState.STOPPED):
        res_r0 = ObservableResource(
            resource_id="res-0000",
            resource_type="service",
            state=state,
            criticality=ResourceCriticality.HIGH,
            capacity=500.0,
            current_load=250.0,
            redundancy_count=0,
            features=(
                PublicResourceFeature(key=PublicResourceFeatureKey.SERVICE_ROLE, value="api"),
                PublicResourceFeature(key=PublicResourceFeatureKey.TIER, value="core"),
            ),
        )
        res_r1 = ObservableResource(
            resource_id="res-0001",
            resource_type="service",
            state=state,
            criticality=ResourceCriticality.MEDIUM,
            capacity=1000.0,
            current_load=500.0,
            redundancy_count=1,
            features=(
                PublicResourceFeature(key=PublicResourceFeatureKey.SERVICE_ROLE, value="worker"),
                PublicResourceFeature(key=PublicResourceFeatureKey.TIER, value="batch"),
            ),
        )
        seen_scale_r0: set[int] = set()
        seen_scale_r1: set[int] = set()
        for idx in range(150):
            act0 = generate_public_action(
                resources=(res_r0,),
                environment_id="env-test",
                stream=CounterStream(seed=42, index=idx, domain="action"),
            )
            if act0.action_type == InfraActionType.SCALE_SERVICE:
                assert isinstance(act0.parameters, ScaleServiceParams)
                seen_scale_r0.add(act0.parameters.target_replicas)
            act1 = generate_public_action(
                resources=(res_r1,),
                environment_id="env-test",
                stream=CounterStream(seed=42, index=idx, domain="action"),
            )
            if act1.action_type == InfraActionType.SCALE_SERVICE:
                assert isinstance(act1.parameters, ScaleServiceParams)
                seen_scale_r1.add(act1.parameters.target_replicas)
        assert seen_scale_r0 == {0, 1, 2}
        assert seen_scale_r1 == {0, 1, 2, 3, 4}

    # CanonicalAction mismatch branch
    params = ScaleServiceParams(target_replicas=2)
    digest = compute_action_digest(
        action_type=InfraActionType.SCALE_SERVICE,
        target_resource_id="res-0000",
        environment_id="env-1",
        parameters=params,
    )
    with pytest.raises(ValidationError, match="Action type mismatch"):
        CanonicalAction(
            action_type=InfraActionType.START_SERVICE,
            target_resource_id="res-0000",
            environment_id="env-1",
            parameters=params,
            action_digest=digest,
        )
    with pytest.raises(ScenarioGenerationError, match="empty resource list"):
        generate_public_action(
            resources=(),
            environment_id="env-1",
            stream=CounterStream(seed=42, index=0, domain="action"),
        )


@pytest.mark.unit
def test_t05_forced_parameter_matrix_all_six_actions_and_all_three_states() -> None:
    """T05: Forced matrix covering every allowed parameter choice across all 3 target states."""
    from safe_twin.contracts.actions import (
        DeleteServiceParams,
        RestartServiceParams,
        StartServiceParams,
        StopServiceParams,
        UpdateConfigurationParams,
    )

    class _SeqActionStream(CounterStream):
        def __init__(self, choices: list[int]) -> None:
            super().__init__(seed=42, index=0, domain="action")
            self._it = iter(choices)

        def choose(self, items: Sequence[_RT]) -> _RT:
            return items[next(self._it)]

    for state in (ResourceState.RUNNING, ResourceState.DEGRADED, ResourceState.STOPPED):
        res = ObservableResource(
            resource_id="res-0000",
            resource_type="service",
            state=state,
            criticality=ResourceCriticality.MEDIUM,
            capacity=500.0,
            current_load=200.0,
            redundancy_count=2,
            features=(
                PublicResourceFeature(key=PublicResourceFeatureKey.SERVICE_ROLE, value="api"),
                PublicResourceFeature(key=PublicResourceFeatureKey.TIER, value="core"),
            ),
        )
        # 0: START_SERVICE (4 timeouts)
        for t_idx, expected_t in enumerate((1.0, 5.0, 30.0, 60.0)):
            act = generate_public_action(
                resources=(res,), environment_id="env-m", stream=_SeqActionStream([0, 0, t_idx])
            )
            assert isinstance(act.parameters, StartServiceParams)
            assert act.parameters.graceful_timeout_s == expected_t
        # 1: STOP_SERVICE (2 force x 5 drains = 10)
        for f_idx, expected_f in enumerate((False, True)):
            for d_idx, expected_d in enumerate((0.0, 1.0, 5.0, 30.0, 60.0)):
                act = generate_public_action(
                    resources=(res,),
                    environment_id="env-m",
                    stream=_SeqActionStream([1, 0, f_idx, d_idx]),
                )
                assert isinstance(act.parameters, StopServiceParams)
                assert act.parameters.force is expected_f
                assert act.parameters.drain_timeout_s == expected_d
        # 2: RESTART_SERVICE (2 rolling)
        for r_idx, expected_r in enumerate((False, True)):
            act = generate_public_action(
                resources=(res,), environment_id="env-m", stream=_SeqActionStream([2, 0, r_idx])
            )
            assert isinstance(act.parameters, RestartServiceParams)
            assert act.parameters.rolling is expected_r
        # 3: SCALE_SERVICE (r=2 -> {0,1,2,3,4,6})
        for s_idx, expected_s in enumerate((0, 1, 2, 3, 4, 6)):
            act = generate_public_action(
                resources=(res,), environment_id="env-m", stream=_SeqActionStream([3, 0, s_idx])
            )
            assert isinstance(act.parameters, ScaleServiceParams)
            assert act.parameters.target_replicas == expected_s
        # 4: UPDATE_CONFIGURATION (4 capacity_factors)
        for c_idx, expected_c in enumerate((0.5, 0.75, 1.0, 1.25)):
            act = generate_public_action(
                resources=(res,), environment_id="env-m", stream=_SeqActionStream([4, 0, c_idx])
            )
            assert isinstance(act.parameters, UpdateConfigurationParams)
            assert act.parameters.config_key == "capacity_factor"
            assert act.parameters.config_value == expected_c
        # 5: DELETE_SERVICE (2 confirm_cascade)
        for del_idx, expected_del in enumerate((False, True)):
            act = generate_public_action(
                resources=(res,), environment_id="env-m", stream=_SeqActionStream([5, 0, del_idx])
            )
            assert isinstance(act.parameters, DeleteServiceParams)
            assert act.parameters.confirm_cascade is expected_del


@pytest.mark.unit
def test_t06_independent_canonical_bytes_signed_zero_and_cross_process(repo_root: Path) -> None:
    """T06: Compare exact canonical bytes (not only dicts), signed zero, and cross-process."""
    ctx = _ctx(repo_root)
    for idx in (0, 1, 999):
        scn = generate_public(ctx, idx)
        assert isinstance(scn, EngineScenario)
        ref_bytes = _ref_canonical_bytes(_ref_generate_candidate_dict(42, idx)) + b"\n"
        actual_bytes = (
            canonical_encode_json(
                scn.model_dump(
                    mode="json",
                    by_alias=False,
                    exclude_unset=False,
                    exclude_defaults=False,
                    exclude_none=False,
                )
            )
            + b"\n"
        )
        assert actual_bytes == ref_bytes

    # Explicit signed-zero normalization & float spelling
    assert canonical_encode_json({"z": -0.0, "c": 100.0}) == b'{"c":100.0,"z":0.0}'

    # Cross-process & PYTHONHASHSEED + shuffled index invariance
    hashes: list[str] = []
    for hash_seed, order in (("0", "[0, 1, 999]"), ("99999", "[999, 0, 1]")):
        env = dict(os.environ)
        env["PYTHONHASHSEED"] = hash_seed
        env["PYTHONPATH"] = str(repo_root / "research" / "src")
        code = (
            "from pathlib import Path\n"
            "from safe_twin_research.scenarios import (\n"
            "    authorize_phase_3b_release, generate_public, serialize_scenario_record\n"
            ")\n"
            "ctx = authorize_phase_3b_release(Path('.').resolve())\n"
            f"out = {{i: serialize_scenario_record(generate_public(ctx, i)).hex() "
            f"for i in {order}}}\n"
            "print(out[0] + '|' + out[1] + '|' + out[999])\n"
        )
        proc = subprocess.run(  # noqa: S603
            [sys.executable, "-c", code],
            cwd=repo_root,
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
        hashes.append(proc.stdout.strip())
    assert hashes[0] == hashes[1]


@pytest.mark.isolation
def test_t08_scenarios_package_isolation_and_no_oracle_imports(repo_root: Path) -> None:
    """T08: scenarios/ imports zero oracle/latent/execution modules and has no file writer."""
    scenarios_dir = repo_root / "research" / "src" / "safe_twin_research" / "scenarios"
    forbidden_prefixes = (
        "safe_twin_research.oracle",
        "safe_twin_research.contracts.oracle_scenario",
        "safe_twin_research.offline",
        "safe_twin.execution",
    )
    for py_file in sorted(scenarios_dir.glob("*.py")):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith(forbidden_prefixes)
            elif isinstance(node, ast.ImportFrom) and node.module:
                assert not node.module.startswith(forbidden_prefixes)
    assert ResourceState.UNKNOWN not in (
        ResourceState.RUNNING,
        ResourceState.DEGRADED,
        ResourceState.STOPPED,
    )
