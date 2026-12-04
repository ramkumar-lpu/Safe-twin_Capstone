"""Provisional M2-B/C/D Tarjan SCC condensation, GFP equilibrium solver, and row budgets."""

from __future__ import annotations

import heapq
from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

from safe_twin_research.oracle.arithmetic import (
    NumericalKernelError,
    down,
    interval_abs,
    interval_add,
    interval_div,
    interval_intersect,
    interval_min,
    interval_mul,
    interval_sub,
    lift_scalar,
)
from safe_twin_research.oracle.contracts import NumericalInterval
from safe_twin_research.oracle.fixtures import ChargedRowIdentity

__all__ = [
    "BudgetTracker",
    "CondensationGraph",
    "EquilibriumResult",
    "SCCNode",
    "SweepRole",
    "compute_scc_condensation",
    "solve_equilibrium",
]

SweepRole = Literal["dag", "shortcut", "upper", "lower", "residual"]
_STOP_TOLERANCE = Fraction(1, 10**10)


@dataclass(frozen=True, slots=True)
class SCCNode:
    """Strongly connected component in deterministic provider-first condensation order."""

    scc_index: int
    members: tuple[str, ...]
    is_cyclic: bool


@dataclass(frozen=True, slots=True)
class CondensationGraph:
    """Deterministic Tarjan SCC condensation over sorted V and sorted consumer->provider edges."""

    resource_ids: tuple[str, ...]
    providers_by_node: dict[str, tuple[str, ...]]
    sccs: tuple[SCCNode, ...]


def compute_scc_condensation(
    resource_ids: tuple[str, ...],
    edges: tuple[tuple[str, str], ...],
) -> CondensationGraph:
    """[PROVISIONAL M2-B] Compute Tarjan SCCs and provider-first ready-queue order (§5.2)."""
    sorted_ids = tuple(sorted(resource_ids))
    if len(set(sorted_ids)) != len(sorted_ids):
        raise ValueError("Duplicate resource_ids in condensation")
    id_set = set(sorted_ids)

    adj: dict[str, list[str]] = {rid: [] for rid in sorted_ids}
    seen_edges: set[tuple[str, str]] = set()
    for src, dst in sorted(edges):
        if src == dst:
            raise ValueError(f"Self-loop edge rejected: {src}")
        if src not in id_set:
            raise ValueError(f"Edge source {src!r} not in resource_ids")
        if (src, dst) in seen_edges:
            raise ValueError(f"Duplicate edge ({src!r}, {dst!r})")
        seen_edges.add((src, dst))
        adj[src].append(dst)

    providers_by_node = {rid: tuple(sorted(adj[rid])) for rid in sorted_ids}

    # Tarjan SCC on internal edges only
    index_counter = 0
    indices: dict[str, int] = {}
    lowlink: dict[str, int] = {}
    on_stack: set[str] = set()
    stack: list[str] = []
    raw_sccs: list[tuple[str, ...]] = []

    def _strongconnect(v: str) -> None:
        nonlocal index_counter
        indices[v] = index_counter
        lowlink[v] = index_counter
        index_counter += 1
        stack.append(v)
        on_stack.add(v)

        for w in providers_by_node[v]:
            if w not in id_set:
                continue
            if w not in indices:
                _strongconnect(w)
                lowlink[v] = min(lowlink[v], lowlink[w])
            elif w in on_stack:
                lowlink[v] = min(lowlink[v], indices[w])

        if lowlink[v] == indices[v]:
            comp: list[str] = []
            while True:
                w = stack.pop()
                on_stack.remove(w)
                comp.append(w)
                if w == v:
                    break
            raw_sccs.append(tuple(sorted(comp)))

    for rid in sorted_ids:
        if rid not in indices:
            _strongconnect(rid)

    # Map node -> raw SCC ID, then topological ready queue tie-broken by smallest resource_id
    node_to_raw: dict[str, int] = {}
    for raw_idx, comp in enumerate(raw_sccs):
        for rid in comp:
            node_to_raw[rid] = raw_idx

    provider_sccs: dict[int, set[int]] = {i: set() for i in range(len(raw_sccs))}
    consumer_sccs: dict[int, set[int]] = {i: set() for i in range(len(raw_sccs))}
    for src, dst in seen_edges:
        if dst in id_set:
            u_scc = node_to_raw[src]
            v_scc = node_to_raw[dst]
            if u_scc != v_scc:
                provider_sccs[u_scc].add(v_scc)
                consumer_sccs[v_scc].add(u_scc)

    remaining_providers = {i: len(deps) for i, deps in provider_sccs.items()}
    ready: list[tuple[str, int]] = []
    for raw_idx, cnt in remaining_providers.items():
        if cnt == 0:
            heapq.heappush(ready, (raw_sccs[raw_idx][0], raw_idx))

    ordered_sccs: list[SCCNode] = []
    while ready:
        _, raw_idx = heapq.heappop(ready)
        comp = raw_sccs[raw_idx]
        ordered_sccs.append(
            SCCNode(scc_index=len(ordered_sccs), members=comp, is_cyclic=(len(comp) > 1))
        )
        for cons in consumer_sccs[raw_idx]:
            remaining_providers[cons] -= 1
            if remaining_providers[cons] == 0:
                heapq.heappush(ready, (raw_sccs[cons][0], cons))

    return CondensationGraph(
        resource_ids=sorted_ids,
        providers_by_node=providers_by_node,
        sccs=tuple(ordered_sccs),
    )


class BudgetTracker:
    """[PROVISIONAL M2-D] Shared charge-before-evaluation F-row budget tracker (no caching)."""

    def __init__(self, *, w_max: int = 50_000, k_max: int = 200) -> None:
        if type(w_max) is not int or not (1 <= w_max <= 50_000):
            raise ValueError(f"w_max must be in [1, 50000], got {w_max!r}")
        if type(k_max) is not int or not (1 <= k_max <= 200):
            raise ValueError(f"k_max must be in [1, 200], got {k_max!r}")
        self.w_max: int = w_max
        self.k_max: int = k_max
        self.charged_rows: int = 0
        self.last_charged_fixture_row: ChargedRowIdentity | None = None
        self.last_row_tuple: tuple[str, int, int, int, SweepRole, str] | None = None

    def charge(
        self,
        *,
        world: str,
        step: int,
        scc_index: int,
        iteration: int,
        sweep_role: SweepRole,
        resource_id: str,
    ) -> None:
        """Charge 1 F-row BEFORE evaluation; raise BUDGET_EXHAUSTED before row w_max + 1."""
        if self.charged_rows >= self.w_max:
            raise NumericalKernelError(
                "BUDGET_EXHAUSTED",
                f"F-row budget ({self.w_max}) exhausted before row {self.charged_rows + 1}",
            )
        self.charged_rows += 1
        self.last_row_tuple = (world, step, scc_index, iteration, sweep_role, resource_id)
        if world == "fixture" and step == 0:
            self.last_charged_fixture_row = ChargedRowIdentity(
                schema_version="1.0.0",
                world="fixture",
                step=0,
                scc_index=scc_index,
                iteration=iteration,
                sweep_role=sweep_role,
                resource_id=resource_id,
            )


@dataclass(frozen=True, slots=True)
class EquilibriumResult:
    """Solved GFP enclosures and budget accounting for one graph evaluation."""

    enclosures: dict[str, NumericalInterval]
    charged_rows: int
    last_charged_fixture_row: ChargedRowIdentity | None


def _eval_f_interval(
    *,
    b_i: NumericalInterval,
    providers: tuple[str, ...],
    a_map: dict[str, NumericalInterval],
    ext_map: dict[str, NumericalInterval],
    sens_map: dict[tuple[str, str], NumericalInterval],
    node_id: str,
) -> NumericalInterval:
    """Evaluate F_i(a) = b_i * g_i(a) intersected with [0, b_i.hi] per Spec v0.8 §5.1."""
    if b_i.is_exact_zero:
        return lift_scalar(0.0)
    if not providers:
        g_i = lift_scalar(1.0)
    else:
        g_i = lift_scalar(1.0)
        for idx, prov in enumerate(providers):
            a_j = ext_map[prov] if prov in ext_map else a_map[prov]
            s_ij = sens_map[(node_id, prov)]
            if s_ij.is_exact_zero or a_j.is_exact_one:
                term = lift_scalar(1.0)
            else:
                one = lift_scalar(1.0)
                term = interval_intersect(
                    interval_add(interval_sub(one, s_ij), interval_mul(s_ij, a_j)),
                    "unit_interval",
                )
            g_i = term if idx == 0 else interval_min(g_i, term)
    return interval_intersect(interval_mul(b_i, g_i), (0.0, b_i.hi))


def _eval_f_point(
    *,
    b_scalar: float,
    b_is_exact_zero: bool,
    providers: tuple[str, ...],
    internal_vec: dict[str, float],
    ext_scalars: dict[str, float],
    ext_exact_ones: dict[str, bool],
    sens_scalars: dict[tuple[str, str], float],
    node_id: str,
) -> NumericalInterval:
    """Evaluate F_lower or F_upper at scalar endpoint inputs (§5.2)."""
    if b_is_exact_zero or b_scalar == 0.0:
        return lift_scalar(0.0)
    b_iv = lift_scalar(b_scalar)
    a_map = {j: lift_scalar(val) for j, val in internal_vec.items()}
    ext_map = {
        j: (lift_scalar(1.0) if (ext_exact_ones.get(j, False) and val == 1.0) else lift_scalar(val))
        for j, val in ext_scalars.items()
    }
    s_map = {(node_id, j): lift_scalar(sens_scalars[(node_id, j)]) for j in providers}
    return _eval_f_interval(
        b_i=b_iv,
        providers=providers,
        a_map=a_map,
        ext_map=ext_map,
        sens_map=s_map,
        node_id=node_id,
    )


def solve_equilibrium(
    *,
    condensation: CondensationGraph,
    b_intervals: dict[str, NumericalInterval],
    edge_sensitivities: dict[tuple[str, str], NumericalInterval],
    external_providers: dict[str, NumericalInterval] | None = None,
    budget: BudgetTracker,
    world: str = "fixture",
    step: int = 0,
) -> EquilibriumResult:
    """[PROVISIONAL M2-C] Solve GFP equilibrium over deterministic SCC condensation (§5.2)."""
    ext = external_providers or {}
    finalized: dict[str, NumericalInterval] = {}
    id_set = set(condensation.resource_ids)

    ext_lo = {j: iv.lo for j, iv in ext.items()}
    ext_hi = {j: iv.hi for j, iv in ext.items()}
    ext_exact_one = {j: iv.is_exact_one for j, iv in ext.items()}

    for scc in condensation.sccs:
        if not scc.is_cyclic:
            node = scc.members[0]
            budget.charge(
                world=world,
                step=step,
                scc_index=scc.scc_index,
                iteration=0,
                sweep_role="dag",
                resource_id=node,
            )
            finalized[node] = _eval_f_interval(
                b_i=b_intervals[node],
                providers=condensation.providers_by_node[node],
                a_map=finalized,
                ext_map=ext,
                sens_map=edge_sensitivities,
                node_id=node,
            )
            continue

        # 1. Exact GFP-at-b shortcut: complete sweep over all sorted members (no early exit)
        scc_set = set(scc.members)
        shortcut_ok = True
        for node in scc.members:
            budget.charge(
                world=world,
                step=step,
                scc_index=scc.scc_index,
                iteration=0,
                sweep_role="shortcut",
                resource_id=node,
            )
            b_i = b_intervals[node]
            if b_i.is_exact_zero:
                continue
            if b_i.lo != b_i.hi:
                shortcut_ok = False
                continue
            for prov in condensation.providers_by_node[node]:
                if edge_sensitivities[(node, prov)].hi > 0.0:
                    if prov in scc_set:
                        if not b_intervals[prov].is_exact_one:
                            shortcut_ok = False
                    elif prov in finalized:
                        if not finalized[prov].is_exact_one:
                            shortcut_ok = False
                    elif not ext[prov].is_exact_one:
                        shortcut_ok = False
        if shortcut_ok:
            for node in scc.members:
                finalized[node] = b_intervals[node]
            continue

        # 2. Conservative contraction bound L_SCC
        row_ls: list[float] = []
        for node in scc.members:
            b_i = b_intervals[node]
            internal_provs = [p for p in condensation.providers_by_node[node] if p in scc_set]
            s_max_i = max(
                (edge_sensitivities[(node, p)].hi for p in internal_provs),
                default=0.0,
            )
            if b_i.is_exact_zero or s_max_i == 0.0:
                row_ls.append(0.0)
            else:
                row_ls.append(interval_mul(lift_scalar(b_i.hi), lift_scalar(s_max_i)).hi)
        l_scc = max(row_ls)
        one_minus_l_lo = down(1.0 - l_scc)
        if one_minus_l_lo <= 0.0:
            raise NumericalKernelError(
                "UNIT_BOUND_SCC",
                f"SCC {scc.scc_index} contraction bound L_SCC={l_scc!r} "
                f"yields 1-L_lo={one_minus_l_lo!r}",
            )

        # Prepare finalized external & downstream-SCC provider bounds
        ext_all_lo = dict(ext_lo)
        ext_all_hi = dict(ext_hi)
        ext_all_one = dict(ext_exact_one)
        for node in scc.members:
            for prov in condensation.providers_by_node[node]:
                if prov in id_set and prov not in scc_set:
                    ext_all_lo[prov] = finalized[prov].lo
                    ext_all_hi[prov] = finalized[prov].hi
                    ext_all_one[prov] = finalized[prov].is_exact_one

        s_lo_map = {
            (node, prov): edge_sensitivities[(node, prov)].lo
            for node in scc.members
            for prov in condensation.providers_by_node[node]
        }
        s_hi_map = {
            (node, prov): edge_sensitivities[(node, prov)].hi
            for node in scc.members
            for prov in condensation.providers_by_node[node]
        }

        # 3. Synchronous 3-sweep cyclic kernel (K_max=200)
        u_old = {node: b_intervals[node].hi for node in scc.members}
        x_old = {node: b_intervals[node].lo for node in scc.members}
        l_cert = {node: 0.0 for node in scc.members}
        u_new = dict(u_old)

        for k in range(1, budget.k_max + 1):
            u_new = {}
            for node in scc.members:
                budget.charge(
                    world=world,
                    step=step,
                    scc_index=scc.scc_index,
                    iteration=k,
                    sweep_role="upper",
                    resource_id=node,
                )
                f_up = _eval_f_point(
                    b_scalar=b_intervals[node].hi,
                    b_is_exact_zero=b_intervals[node].is_exact_zero,
                    providers=condensation.providers_by_node[node],
                    internal_vec=u_old,
                    ext_scalars=ext_all_hi,
                    ext_exact_ones=ext_all_one,
                    sens_scalars=s_lo_map,
                    node_id=node,
                )
                u_new[node] = min(u_old[node], f_up.hi)

            x_new: dict[str, float] = {}
            for node in scc.members:
                budget.charge(
                    world=world,
                    step=step,
                    scc_index=scc.scc_index,
                    iteration=k,
                    sweep_role="lower",
                    resource_id=node,
                )
                f_lo = _eval_f_point(
                    b_scalar=b_intervals[node].lo,
                    b_is_exact_zero=b_intervals[node].is_exact_zero,
                    providers=condensation.providers_by_node[node],
                    internal_vec=x_old,
                    ext_scalars=ext_all_lo,
                    ext_exact_ones=ext_all_one,
                    sens_scalars=s_hi_map,
                    node_id=node,
                )
                x_new[node] = min(b_intervals[node].lo, max(0.0, f_lo.lo))

            r_upper = 0.0
            for node in scc.members:
                budget.charge(
                    world=world,
                    step=step,
                    scc_index=scc.scc_index,
                    iteration=k,
                    sweep_role="residual",
                    resource_id=node,
                )
                f_res = _eval_f_point(
                    b_scalar=b_intervals[node].lo,
                    b_is_exact_zero=b_intervals[node].is_exact_zero,
                    providers=condensation.providers_by_node[node],
                    internal_vec=x_new,
                    ext_scalars=ext_all_lo,
                    ext_exact_ones=ext_all_one,
                    sens_scalars=s_hi_map,
                    node_id=node,
                )
                res_i = interval_abs(interval_sub(f_res, lift_scalar(x_new[node]))).hi
                r_upper = max(r_upper, res_i)

            rho = interval_div(lift_scalar(r_upper), lift_scalar(one_minus_l_lo)).hi
            for node in scc.members:
                l_cert[node] = max(l_cert[node], max(0.0, down(x_new[node] - rho)))
                if l_cert[node] > u_new[node]:
                    raise NumericalKernelError(
                        "EMPTY_INTERVAL",
                        f"Certified lower bound {l_cert[node]} > upper {u_new[node]} at {node}",
                    )

            max_gap = max(Fraction(u_new[node]) - Fraction(l_cert[node]) for node in scc.members)
            if Fraction(rho) <= _STOP_TOLERANCE and max_gap <= _STOP_TOLERANCE:
                break
            u_old = u_new
            x_old = x_new

        for node in scc.members:
            if b_intervals[node].is_exact_zero:
                finalized[node] = lift_scalar(0.0)
            else:
                finalized[node] = interval_intersect(
                    NumericalInterval(
                        schema_version="1.0.0",
                        lo=l_cert[node],
                        hi=u_new[node],
                        is_exact_zero=False,
                        is_exact_one=False,
                    ),
                    "unit_interval",
                )

    return EquilibriumResult(
        enclosures=finalized,
        charged_rows=budget.charged_rows,
        last_charged_fixture_row=budget.last_charged_fixture_row,
    )
