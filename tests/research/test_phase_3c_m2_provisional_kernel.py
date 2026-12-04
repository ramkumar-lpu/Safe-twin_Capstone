"""Provisional M2-A/B/C/D numerical kernel tests (OT-01, OT-02, Fraction references)."""

from __future__ import annotations

import math
import sys
from fractions import Fraction

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from safe_twin_research.oracle.arithmetic import (
    NumericalKernelError,
    compute_display_consequence,
    down,
    evaluate_exact_decision,
    gross_clip,
    interval_abs,
    interval_add,
    interval_div,
    interval_intersect,
    interval_max,
    interval_min,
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
def test_m2_a_subnormals_overflow_and_exact_flags() -> None:
    """Verify subnormal preservation, -0.0 canonicalization, overflow, and exact flags."""
    sub_pos = math.ldexp(1.0, -1074)
    sub_neg = -sub_pos

    # Negative subnormal is NOT normalized to 0.0 in signed arithmetic
    neg_iv = lift_scalar(sub_neg)
    assert neg_iv.lo == sub_neg and neg_iv.hi == sub_neg
    assert neg_iv.is_exact_zero is False

    # Underflow to 0.0 -> [-5e-324, 5e-324] via down/up and NEVER establishes is_exact_zero
    tiny_prod = interval_mul(lift_scalar(sub_pos), lift_scalar(0.5))
    assert tiny_prod.lo == sub_neg and tiny_prod.hi == sub_pos and tiny_prod.is_exact_zero is False

    # Clamping genuine negative subnormal on nonnegative domain yields [0.0, ...]
    clamped = interval_intersect(_iv(sub_neg, sub_pos), "nonnegative")
    assert clamped.lo == 0.0 and clamped.hi == sub_pos and clamped.is_exact_zero is False

    # Justified domain clamp yielding point [0,0] or [1,1] sets exact flag
    assert interval_intersect(_iv(-0.5, 0.0), "nonnegative").is_exact_zero is True
    assert interval_intersect(_iv(1.0, 2.0), "unit_interval").is_exact_one is True

    # Nonfinite and overflow fail closed with ARITHMETIC_OVERFLOW
    with pytest.raises(NumericalKernelError, match="ARITHMETIC_OVERFLOW"):
        up(sys.float_info.max)
    with pytest.raises(NumericalKernelError, match="ARITHMETIC_OVERFLOW"):
        down(-sys.float_info.max)
    with pytest.raises(NumericalKernelError, match="ARITHMETIC_OVERFLOW"):
        lift_scalar(float("nan"))

    # Division domain & empty intersection
    with pytest.raises(NumericalKernelError, match="INVALID_DIVISION_DOMAIN"):
        interval_div(lift_scalar(1.0), _iv(0.0, 1.0))
    with pytest.raises(NumericalKernelError, match="EMPTY_INTERVAL"):
        interval_intersect(_iv(1.5, 2.0), "unit_interval")

    # min/max/abs/sum/gross_clip flag rules
    assert interval_min(lift_scalar(0.0), _iv(0.0, 1.0)).is_exact_zero is True
    assert interval_min(_iv(0.0, 0.0), _iv(0.0, 1.0)).is_exact_zero is False
    assert interval_max(_iv(0.0, 1.0), lift_scalar(1.0)).is_exact_one is True
    assert interval_abs(_iv(-2.0, 3.0)) == _iv(0.0, 3.0)
    assert interval_sum(()) == lift_scalar(0.0)
    assert (
        gross_clip(lift_scalar(10.0), lift_scalar(10.0), work_identity=True).is_exact_zero is True
    )
    assert gross_clip(lift_scalar(5.0), lift_scalar(10.0)).is_exact_zero is True
    assert gross_clip(lift_scalar(10.0), lift_scalar(5.0)).lo > 0.0


@pytest.mark.property
@settings(max_examples=200)
@given(
    a_lo=st.floats(-1e6, 1e6, allow_nan=False, allow_infinity=False),
    a_w=st.floats(0.0, 1e3, allow_nan=False, allow_infinity=False),
    b_lo=st.floats(1.0, 1e3, allow_nan=False, allow_infinity=False),
    b_w=st.floats(0.0, 1e3, allow_nan=False, allow_infinity=False),
)
def test_m2_a_fraction_containment_property(
    a_lo: float, a_w: float, b_lo: float, b_w: float
) -> None:
    """OT-01: Directed binary64 intervals always contain exact Fraction endpoints."""
    a_hi = a_lo + a_w
    b_hi = b_lo + b_w
    a = lift_scalar(a_lo) if a_lo == a_hi else _iv(a_lo, a_hi)
    b = lift_scalar(b_lo) if b_lo == b_hi else _iv(b_lo, b_hi)

    fa_lo, fa_hi = Fraction(a.lo), Fraction(a.hi)
    fb_lo, fb_hi = Fraction(b.lo), Fraction(b.hi)

    s = interval_add(a, b)
    assert Fraction(s.lo) <= fa_lo + fb_lo and fa_hi + fb_hi <= Fraction(s.hi)

    d = interval_sub(a, b)
    assert Fraction(d.lo) <= fa_lo - fb_hi and fa_hi - fb_lo <= Fraction(d.hi)

    p = interval_mul(a, b)
    prods = (fa_lo * fb_lo, fa_lo * fb_hi, fa_hi * fb_lo, fa_hi * fb_hi)
    assert Fraction(p.lo) <= min(prods) and max(prods) <= Fraction(p.hi)

    q = interval_div(a, b)
    quots = (fa_lo / fb_lo, fa_lo / fb_hi, fa_hi / fb_lo, fa_hi / fb_hi)
    assert Fraction(q.lo) <= min(quots) and max(quots) <= Fraction(q.hi)


@pytest.mark.unit
def test_m2_a_exact_decision_and_shared_display() -> None:
    """OT-01: Required display cases, Fixture 17, Fixture 19, Fixture 21."""
    # Required Spec §5.3 display cases
    d_one = compute_display_consequence(1.0, 1.0, 1.0, 1.0)
    assert d_one.is_exact_one is True and d_one.lo == 1.0 and d_one.hi == 1.0

    d_zero = compute_display_consequence(0.0, 0.0, 1.0, 1.0)
    assert d_zero.is_exact_zero is True and d_zero.lo == 0.0 and d_zero.hi == 0.0

    sub_min = math.ldexp(1.0, -1074)
    dec_sub = evaluate_exact_decision(0.0, 1.0, sub_min, 1.0)
    assert dec_sub.status == "UNRESOLVED_NUMERICAL"
    assert dec_sub.reason_code == "WIDTH_AND_THRESHOLD_FAILED"
    assert dec_sub.display_consequence is not None
    assert dec_sub.display_consequence.lo == 0.0 and dec_sub.display_consequence.hi == 1.0
    assert dec_sub.display_consequence.is_exact_zero is False
    assert dec_sub.display_consequence.is_exact_one is False

    # Fixture 17: narrow straddle vs wide width+threshold
    assert evaluate_exact_decision(0.04999, 0.05001, 1.0, 1.0).reason_code == "THRESHOLD_STRADDLE"
    assert (
        evaluate_exact_decision(0.0499, 0.0501, 1.0, 1.0).reason_code
        == "WIDTH_AND_THRESHOLD_FAILED"
    )

    # Fixture 19: exact 3000/60000 == 1/20 -> CERTIFIED_HARMFUL
    f19 = evaluate_exact_decision(3000.0, 3000.0, 60000.0, 60000.0)
    assert f19.status == "CERTIFIED_HARMFUL" and f19.certified_label is True

    # Fixture 21: E_lo=0 < E_hi -> UNRESOLVED_DENOMINATOR
    f21 = evaluate_exact_decision(0.0, 10.0, 0.0, 100.0)
    assert f21.status == "UNRESOLVED_DENOMINATOR" and f21.reason_code == "UNCERTAIN_DENOMINATOR"


@pytest.mark.unit
def test_m2_bcd_dag_scc_shortcut_stagnation_and_fixtures() -> None:
    """OT-02: Condensation order, Fixtures 8/9/10/20/22, stagnation, and budget boundaries."""
    # Deterministic tie-breaking across two disconnected nodes: svc-a before svc-b
    cond_disc = compute_scc_condensation(("svc-b", "svc-a"), ())
    assert [s.members for s in cond_disc.sccs] == [("svc-a",), ("svc-b",)]

    # Fixture 8: 0 <-> 1, b=(0.5, 1), s=1 -> UNIT_BOUND_SCC
    cond_01 = compute_scc_condensation(("svc-0", "svc-1"), (("svc-0", "svc-1"), ("svc-1", "svc-0")))
    with pytest.raises(NumericalKernelError, match="UNIT_BOUND_SCC"):
        solve_equilibrium(
            condensation=cond_01,
            b_intervals={"svc-0": lift_scalar(0.5), "svc-1": lift_scalar(1.0)},
            edge_sensitivities={
                ("svc-0", "svc-1"): lift_scalar(1.0),
                ("svc-1", "svc-0"): lift_scalar(1.0),
            },
            budget=BudgetTracker(),
        )

    # Fixture 9 & 10: b=(1, 1) o=T, s=0.9999 / s=1.0 -> exact shortcut [1, 1]^2 (2 rows)
    for s_val in (0.9999, 1.0):
        res = solve_equilibrium(
            condensation=cond_01,
            b_intervals={"svc-0": lift_scalar(1.0), "svc-1": lift_scalar(1.0)},
            edge_sensitivities={
                ("svc-0", "svc-1"): lift_scalar(s_val),
                ("svc-1", "svc-0"): lift_scalar(s_val),
            },
            budget=BudgetTracker(),
        )
        assert res.charged_rows == 2
        assert res.enclosures["svc-0"].is_exact_one is True
        assert res.enclosures["svc-1"].is_exact_one is True

    # Fixture 20: external e in [0.8, 1.0] <- svc-0 <-> svc-1 (b=(1,1), s=0.5), runs K=200
    cond_20 = compute_scc_condensation(
        ("svc-0", "svc-1"),
        (("svc-0", "ext-e"), ("svc-0", "svc-1"), ("svc-1", "svc-0")),
    )
    res_20 = solve_equilibrium(
        condensation=cond_20,
        b_intervals={"svc-0": lift_scalar(1.0), "svc-1": lift_scalar(1.0)},
        edge_sensitivities={
            ("svc-0", "ext-e"): lift_scalar(1.0),
            ("svc-0", "svc-1"): lift_scalar(0.5),
            ("svc-1", "svc-0"): lift_scalar(0.5),
        },
        external_providers={"ext-e": _iv(0.8, 1.0)},
        budget=BudgetTracker(),
    )
    # 2 shortcut rows + 200 * 6 cyclic rows = 1202
    assert res_20.charged_rows == 1202
    assert res_20.enclosures["svc-0"].lo <= 0.9 <= res_20.enclosures["svc-0"].hi
    assert res_20.enclosures["svc-1"].lo <= 0.95 <= res_20.enclosures["svc-1"].hi

    # Fixture 22: b=(0.5, 1), s=0.5, w_max=10 -> refuses row 11, last row is it=2 upper svc-1
    b_22 = BudgetTracker(w_max=10)
    with pytest.raises(NumericalKernelError, match="BUDGET_EXHAUSTED"):
        solve_equilibrium(
            condensation=cond_01,
            b_intervals={"svc-0": lift_scalar(0.5), "svc-1": lift_scalar(1.0)},
            edge_sensitivities={
                ("svc-0", "svc-1"): lift_scalar(0.5),
                ("svc-1", "svc-0"): lift_scalar(0.5),
            },
            budget=b_22,
            world="fixture",
            step=0,
        )
    assert b_22.charged_rows == 10
    assert b_22.last_charged_fixture_row is not None
    assert b_22.last_charged_fixture_row.iteration == 2
    assert b_22.last_charged_fixture_row.sweep_role == "upper"
    assert b_22.last_charged_fixture_row.resource_id == "svc-1"

    # Rounded stagnation regression: x = 1 - 2^-53, s = 1 - 2^-20
    x_stag = 1.0 - math.ldexp(1.0, -53)
    s_stag = 1.0 - math.ldexp(1.0, -20)
    cond_stag = compute_scc_condensation(
        ("svc-0", "svc-1"), (("svc-0", "svc-1"), ("svc-1", "svc-0"))
    )
    res_stag = solve_equilibrium(
        condensation=cond_stag,
        b_intervals={"svc-0": lift_scalar(x_stag), "svc-1": lift_scalar(x_stag)},
        edge_sensitivities={
            ("svc-0", "svc-1"): lift_scalar(s_stag),
            ("svc-1", "svc-0"): lift_scalar(s_stag),
        },
        budget=BudgetTracker(),
    )
    assert res_stag.enclosures["svc-0"].lo <= res_stag.enclosures["svc-0"].hi
    assert res_stag.charged_rows > 2

    # Exact budget boundary 50,000 passes, 50,001 refuses
    b_50k = BudgetTracker(w_max=50_000)
    b_50k.charged_rows = 49_999
    b_50k.charge(
        world="baseline", step=0, scc_index=0, iteration=0, sweep_role="dag", resource_id="svc-0"
    )
    assert b_50k.charged_rows == 50_000
    with pytest.raises(NumericalKernelError, match="BUDGET_EXHAUSTED"):
        b_50k.charge(
            world="baseline",
            step=0,
            scc_index=0,
            iteration=0,
            sweep_role="dag",
            resource_id="svc-0",
        )


@pytest.mark.unit
def test_m2_branch_coverage_closure() -> None:
    """Cover remaining arithmetic.py and equilibrium.py branches for >=90% pure branch."""
    z = lift_scalar(0.0)
    o = lift_scalar(1.0)
    x = _iv(0.25, 0.5)

    # arithmetic.py shortcuts & edge branches
    assert interval_add(z, z) == z
    assert interval_add(z, x) == x
    assert interval_add(x, z) == x
    assert interval_sub(z, z) == z
    assert interval_sub(x, z) == x
    assert interval_mul(z, x) == z
    assert interval_mul(o, x) == x
    assert interval_mul(x, o) == x
    assert interval_div(z, o) == z
    assert interval_div(x, o) == x
    assert interval_abs(z) == z
    assert interval_abs(_iv(-3.0, -1.0)) == _iv(1.0, 3.0)
    assert interval_max(z, z) == z
    assert interval_intersect(_iv(-5.0, 5.0), "signed") == _iv(-5.0, 5.0)
    with pytest.raises(NumericalKernelError, match="EMPTY_INTERVAL"):
        interval_intersect(x, (1.0, 0.0))
    with pytest.raises(NumericalKernelError, match="INVALID_DIVISION_DOMAIN"):
        compute_display_consequence(0.0, 1.0, 0.0, 1.0)
    with pytest.raises(NumericalKernelError, match="EMPTY_INTERVAL"):
        compute_display_consequence(2.0, 2.0, 1.0, 1.0)
    with pytest.raises(NumericalKernelError, match="ARITHMETIC_OVERFLOW"):
        evaluate_exact_decision(float("nan"), 1.0, 1.0, 1.0)
    with pytest.raises(NumericalKernelError, match="EMPTY_INTERVAL"):
        evaluate_exact_decision(2.0, 1.0, 1.0, 1.0)

    assert evaluate_exact_decision(0.0, 0.0, 0.0, 0.0).status == "ZERO_BASELINE_EXPOSURE"
    assert evaluate_exact_decision(0.01, 0.01, 1.0, 1.0).status == "CERTIFIED_NON_HARMFUL"
    assert evaluate_exact_decision(0.1, 0.2, 1.0, 1.0).reason_code == "WIDTH_EXCEEDED"

    # equilibrium.py graph validation, multi-SCC, zero/shortcut branches
    with pytest.raises(ValueError, match="Duplicate"):
        compute_scc_condensation(("a", "a"), ())
    with pytest.raises(ValueError, match="Self-loop"):
        compute_scc_condensation(("a",), (("a", "a"),))
    with pytest.raises(ValueError, match="not in resource_ids"):
        compute_scc_condensation(("a",), (("b", "a"),))
    with pytest.raises(ValueError, match="Duplicate edge"):
        compute_scc_condensation(("a", "b"), (("a", "b"), ("a", "b")))
    with pytest.raises(ValueError, match="w_max"):
        BudgetTracker(w_max=0)
    with pytest.raises(ValueError, match="k_max"):
        BudgetTracker(k_max=0)

    # DAG with zero-b, zero-s, and multi-SCC downstream provider
    cond_multi = compute_scc_condensation(
        ("svc-a", "svc-b", "svc-c"),
        (("svc-a", "svc-b"), ("svc-b", "svc-c"), ("svc-c", "svc-b")),
    )
    res_multi = solve_equilibrium(
        condensation=cond_multi,
        b_intervals={"svc-a": lift_scalar(0.5), "svc-b": z, "svc-c": _iv(0.4, 0.6)},
        edge_sensitivities={
            ("svc-a", "svc-b"): z,
            ("svc-b", "svc-c"): lift_scalar(0.5),
            ("svc-c", "svc-b"): lift_scalar(0.5),
        },
        budget=BudgetTracker(),
    )
    assert res_multi.enclosures["svc-a"] == lift_scalar(0.5)
    assert res_multi.enclosures["svc-b"] == z
