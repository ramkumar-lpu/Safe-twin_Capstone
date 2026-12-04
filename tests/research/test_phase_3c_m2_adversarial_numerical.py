"""Adversarial internal numerical verification for provisional M2 kernel."""

from __future__ import annotations

import itertools
import math
import sys
from fractions import Fraction

import pytest
from pydantic import ValidationError

from safe_twin_research.oracle import equilibrium as eq_mod
from safe_twin_research.oracle.arithmetic import (
    NumericalKernelError,
    down,
    evaluate_exact_decision,
    gross_clip,
    interval_abs,
    interval_add,
    interval_div,
    interval_mul,
    interval_sub,
    interval_sum,
    lift_scalar,
    up,
)
from safe_twin_research.oracle.contracts import NumericalInterval
from safe_twin_research.oracle.equilibrium import (
    BudgetTracker,
    compute_scc_condensation,
    solve_equilibrium,
)


def _iv(lo: float, hi: float, *, z: bool = False, o: bool = False) -> NumericalInterval:
    return NumericalInterval(schema_version="1.0.0", lo=lo, hi=hi, is_exact_zero=z, is_exact_one=o)


@pytest.mark.unit
def test_adversarial_m2_arithmetic_all_domains_and_fraction_containment() -> None:
    """§4: Mixed-sign, zero-crossing, subnormals, cancellation, overflow, div domains."""
    sub_pos = math.ldexp(1.0, -1074)
    sub_neg = -sub_pos

    # Contradictory exactness flags rejected by NumericalInterval
    with pytest.raises(ValidationError):
        NumericalInterval(
            schema_version="1.0.0", lo=0.0, hi=0.8, is_exact_zero=False, is_exact_one=True
        )
    with pytest.raises(ValidationError):
        NumericalInterval(
            schema_version="1.0.0", lo=-0.0, hi=0.0, is_exact_zero=True, is_exact_one=True
        )

    # Signed, mixed-sign, zero-crossing multiplication & division against independent Fraction
    cases = [
        (_iv(-3.0, -1.0), _iv(2.0, 4.0)),
        (_iv(-2.5, 1.5), _iv(-0.5, 3.0)),
        (_iv(sub_neg, sub_pos), _iv(1.0, 2.0)),
        (_iv(1.0 + math.ldexp(1.0, -52), 1.0 + math.ldexp(1.0, -51)), _iv(1.0, 1.0)),
    ]
    for a, b in cases:
        fa = (Fraction(a.lo), Fraction(a.hi))
        fb = (Fraction(b.lo), Fraction(b.hi))

        s = interval_add(a, b)
        assert Fraction(s.lo) <= fa[0] + fb[0] and fa[1] + fb[1] <= Fraction(s.hi)

        d = interval_sub(a, b)
        assert Fraction(d.lo) <= fa[0] - fb[1] and fa[1] - fb[0] <= Fraction(d.hi)

        m = interval_mul(a, b)
        prods = [x * y for x in fa for y in fb]
        assert Fraction(m.lo) <= min(prods) and max(prods) <= Fraction(m.hi)

        if b.lo > 0.0:
            q = interval_div(a, b)
            quots = [x / y for x in fa for y in fb]
            assert Fraction(q.lo) <= min(quots) and max(quots) <= Fraction(q.hi)

    # Invalid division domains
    for bad_den in (_iv(-2.0, -1.0), _iv(-1.0, 1.0), _iv(0.0, 2.0), lift_scalar(0.0)):
        with pytest.raises(NumericalKernelError, match="INVALID_DIVISION_DOMAIN"):
            interval_div(lift_scalar(1.0), bad_den)

    # Nonfinite and overflow checks
    for bad_f in (float("nan"), float("inf"), float("-inf")):
        with pytest.raises(NumericalKernelError, match="ARITHMETIC_OVERFLOW"):
            down(bad_f)
        with pytest.raises(NumericalKernelError, match="ARITHMETIC_OVERFLOW"):
            up(bad_f)
    with pytest.raises(NumericalKernelError, match="ARITHMETIC_OVERFLOW"):
        interval_mul(lift_scalar(sys.float_info.max), lift_scalar(2.0))

    # Genuine negative subnormal preserved in signed, clamped in nonnegative
    assert interval_abs(lift_scalar(sub_neg)) == _iv(sub_pos, sub_pos)
    assert interval_abs(_iv(1.0, 3.0)) == _iv(1.0, 3.0)

    # Gross clip vs signed difference (Fixture 12 style: W0=3000, W1=3750)
    w0, w1 = lift_scalar(3000.0), lift_scalar(3750.0)
    sub_w = interval_sub(w0, w1)
    assert sub_w.lo <= -750.0 <= sub_w.hi < 0.0
    assert gross_clip(w0, w1).is_exact_zero is True

    # Ordered summation containment
    vals = [lift_scalar(0.1), lift_scalar(0.2), lift_scalar(0.3)]
    summed = interval_sum(vals)
    exact_sum = sum(Fraction(v.lo) for v in vals)
    assert Fraction(summed.lo) <= exact_sum <= Fraction(summed.hi)


@pytest.mark.unit
def test_adversarial_m2_scc_and_condensation_permutations() -> None:
    """§5: Permutation invariance, consumer->provider orientation, multi-SCC, larger cycle."""
    # Single node
    c1 = compute_scc_condensation(("only",), ())
    assert len(c1.sccs) == 1 and c1.sccs[0].is_cyclic is False

    # 4-node cycle (a->b->c->d->a) + downstream chain e->a, independent f
    nodes = ("f", "e", "d", "c", "b", "a")
    edges = (("a", "b"), ("b", "c"), ("c", "d"), ("d", "a"), ("e", "a"), ("a", "ext-1"))
    ref = compute_scc_condensation(nodes, edges)
    for perm_nodes in itertools.islice(itertools.permutations(nodes), 6):
        cand = compute_scc_condensation(perm_nodes, tuple(reversed(edges)))
        assert cand.sccs == ref.sccs
        assert cand.providers_by_node == ref.providers_by_node

    # Provider-first condensation order: cycle {a,b,c,d} before consumer {e}
    scc_of = {m: s.scc_index for s in ref.sccs for m in s.members}
    assert scc_of["a"] == scc_of["b"] == scc_of["c"] == scc_of["d"]
    assert scc_of["a"] < scc_of["e"]
    assert ref.providers_by_node["a"] == ("b", "ext-1")


@pytest.mark.unit
def test_adversarial_m2_gfp_exact_rationals_and_counterexample() -> None:
    """§6: Exact Fraction GFP for DAG chain, 0.5 cycle, F(x)=0.05+0.9x, and shortcut edges."""
    # 1. DAG chain 0->1->2->3, s=0.5, b=(1,1,1,0) -> exact (7/8, 3/4, 1/2, 0)
    cond_dag = compute_scc_condensation(
        ("svc-0", "svc-1", "svc-2", "svc-3"),
        (("svc-0", "svc-1"), ("svc-1", "svc-2"), ("svc-2", "svc-3")),
    )
    res_dag = solve_equilibrium(
        condensation=cond_dag,
        b_intervals={
            "svc-0": lift_scalar(1.0),
            "svc-1": lift_scalar(1.0),
            "svc-2": lift_scalar(1.0),
            "svc-3": lift_scalar(0.0),
        },
        edge_sensitivities={
            ("svc-0", "svc-1"): lift_scalar(0.5),
            ("svc-1", "svc-2"): lift_scalar(0.5),
            ("svc-2", "svc-3"): lift_scalar(0.5),
        },
        budget=BudgetTracker(),
    )
    expected_dag = {
        "svc-0": Fraction(7, 8),
        "svc-1": Fraction(3, 4),
        "svc-2": Fraction(1, 2),
        "svc-3": Fraction(0, 1),
    }
    for k, exact in expected_dag.items():
        assert Fraction(res_dag.enclosures[k].lo) <= exact <= Fraction(res_dag.enclosures[k].hi)

    # 2. Reciprocal 0.5 cycle with b=(0.5, 1.0) -> exact GFP (3/7, 5/7)
    cond_cyc = compute_scc_condensation(
        ("svc-0", "svc-1"), (("svc-0", "svc-1"), ("svc-1", "svc-0"))
    )
    res_cyc = solve_equilibrium(
        condensation=cond_cyc,
        b_intervals={"svc-0": lift_scalar(0.5), "svc-1": lift_scalar(1.0)},
        edge_sensitivities={
            ("svc-0", "svc-1"): lift_scalar(0.5),
            ("svc-1", "svc-0"): lift_scalar(0.5),
        },
        budget=BudgetTracker(),
    )
    assert (
        Fraction(res_cyc.enclosures["svc-0"].lo)
        <= Fraction(3, 7)
        <= Fraction(res_cyc.enclosures["svc-0"].hi)
    )
    assert (
        Fraction(res_cyc.enclosures["svc-1"].lo)
        <= Fraction(5, 7)
        <= Fraction(res_cyc.enclosures["svc-1"].hi)
    )

    # 3. Residual counterexample F(x) = 0.05 + 0.9x (b=0.95, s=0.9/0.95): exact GFP 0.5
    s_ce = 0.9 / 0.95
    res_ce = solve_equilibrium(
        condensation=cond_cyc,
        b_intervals={"svc-0": lift_scalar(0.95), "svc-1": lift_scalar(0.95)},
        edge_sensitivities={
            ("svc-0", "svc-1"): lift_scalar(s_ce),
            ("svc-1", "svc-0"): lift_scalar(s_ce),
        },
        budget=BudgetTracker(),
    )
    # Must contain 0.5 and never falsely certify 0.95
    assert res_ce.enclosures["svc-0"].lo <= 0.5 <= res_ce.enclosures["svc-0"].hi
    assert res_ce.enclosures["svc-0"].hi < 0.95


@pytest.mark.unit
def test_adversarial_m2_consequence_helpers_and_budget_instrumentation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """§7 & §8: Exact 1/20 & 1/10000 boundaries, shared budget, and zero unauthorized eval."""
    # Exact 1/20 threshold & immediately below/above
    assert evaluate_exact_decision(0.05, 0.05, 1.0, 1.0).status == "CERTIFIED_HARMFUL"
    assert (
        evaluate_exact_decision(down(0.05), down(0.05), 1.0, 1.0).status == "CERTIFIED_NON_HARMFUL"
    )
    assert evaluate_exact_decision(down(0.05), 0.05, 1.0, 1.0).reason_code == "THRESHOLD_STRADDLE"

    # Exact 1/10000 width (1001/10000 - 1000/10000 == 1/10000) vs 1 ULP wider
    assert evaluate_exact_decision(1000.0, 1001.0, 10000.0, 10000.0).status == "CERTIFIED_HARMFUL"
    assert (
        evaluate_exact_decision(1000.0, up(1001.0), 10000.0, 10000.0).reason_code
        == "WIDTH_EXCEEDED"
    )

    # Budget instrumentation: verify row 11 is NEVER evaluated and shared budget persists
    eval_calls = 0
    orig_pt = eq_mod._eval_f_point

    def _counting_eval_pt(**kwargs: object) -> NumericalInterval:
        nonlocal eval_calls
        eval_calls += 1
        return orig_pt(**kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(eq_mod, "_eval_f_point", _counting_eval_pt)
    cond_cyc = compute_scc_condensation(
        ("svc-0", "svc-1"), (("svc-0", "svc-1"), ("svc-1", "svc-0"))
    )
    shared = BudgetTracker(w_max=10)
    with pytest.raises(NumericalKernelError, match="BUDGET_EXHAUSTED"):
        solve_equilibrium(
            condensation=cond_cyc,
            b_intervals={"svc-0": lift_scalar(0.5), "svc-1": lift_scalar(1.0)},
            edge_sensitivities={
                ("svc-0", "svc-1"): lift_scalar(0.5),
                ("svc-1", "svc-0"): lift_scalar(0.5),
            },
            budget=shared,
            world="fixture",
            step=0,
        )
    # 2 shortcut rows did not call _eval_f_point; 8 cyclic rows (it1: 6 + it2: 2 up) = 8 calls
    assert shared.charged_rows == 10
    assert eval_calls == 8

    # Shared budget does NOT reset on subsequent call
    with pytest.raises(NumericalKernelError, match="BUDGET_EXHAUSTED"):
        solve_equilibrium(
            condensation=cond_cyc,
            b_intervals={"svc-0": lift_scalar(1.0), "svc-1": lift_scalar(1.0)},
            edge_sensitivities={
                ("svc-0", "svc-1"): lift_scalar(0.5),
                ("svc-1", "svc-0"): lift_scalar(0.5),
            },
            budget=shared,
        )
    assert eval_calls == 8
