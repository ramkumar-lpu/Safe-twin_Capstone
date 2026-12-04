"""Phase 3C M2-R1 numerical closure regressions (M2-01, M2-02, M2-03)."""

from __future__ import annotations

import math
from fractions import Fraction

import pytest

from safe_twin_research.oracle.arithmetic import (
    NumericalKernelError,
    compute_display_consequence,
    down,
    evaluate_exact_decision,
    interval_min,
    lift_scalar,
)
from safe_twin_research.oracle.contracts import NumericalInterval
from safe_twin_research.oracle.equilibrium import (
    BudgetTracker,
    compute_scc_condensation,
    solve_equilibrium,
)


def _unproved_iv(lo: float, hi: float) -> NumericalInterval:
    return NumericalInterval(
        schema_version="1.0.0",
        lo=lo,
        hi=hi,
        is_exact_zero=False,
        is_exact_one=False,
    )


# ---------------------------------------------------------------------------
# M2-01: SCC-local shortcut & external/finalized exact-one evidence
# ---------------------------------------------------------------------------


def test_m2_01_auditor_four_resource_graph_and_permuted_external_equivalents() -> None:
    # 1. Exact four-resource auditor graph: A=B=P=1, Q=0; A<->B (0.5), A->P (1), P->Q (1)
    b = {
        "A": lift_scalar(1.0),
        "B": lift_scalar(1.0),
        "P": lift_scalar(1.0),
        "Q": lift_scalar(0.0),
    }
    sens = {
        ("A", "B"): lift_scalar(0.5),
        ("B", "A"): lift_scalar(0.5),
        ("A", "P"): lift_scalar(1.0),
        ("P", "Q"): lift_scalar(1.0),
    }
    cond = compute_scc_condensation(("A", "B", "P", "Q"), tuple(sens.keys()))
    res = solve_equilibrium(
        condensation=cond,
        b_intervals=b,
        edge_sensitivities=sens,
        external_providers={},
        budget=BudgetTracker(w_max=50_000),
        world="fixture",
        step=0,
    )
    assert res.enclosures["Q"].is_exact_zero
    assert Fraction(res.enclosures["P"].lo) <= Fraction(0) <= Fraction(res.enclosures["P"].hi)
    assert Fraction(res.enclosures["A"].lo) <= Fraction(0) <= Fraction(res.enclosures["A"].hi)
    assert Fraction(res.enclosures["B"].lo) <= Fraction(1, 2) <= Fraction(res.enclosures["B"].hi)
    assert res.enclosures["A"].is_exact_one is False
    assert res.enclosures["B"].is_exact_one is False
    assert res.charged_rows > 4

    # 2. Equivalent external-provider fixture with permuted resource and edge order
    b_ext = {"B": lift_scalar(1.0), "A": lift_scalar(1.0)}
    sens_ext = {
        ("B", "A"): lift_scalar(0.5),
        ("A", "P"): lift_scalar(1.0),
        ("A", "B"): lift_scalar(0.5),
    }
    cond_ext = compute_scc_condensation(("B", "A"), tuple(sens_ext.keys()))
    res_ext = solve_equilibrium(
        condensation=cond_ext,
        b_intervals=b_ext,
        edge_sensitivities=sens_ext,
        external_providers={"P": lift_scalar(0.0)},
        budget=BudgetTracker(w_max=50_000),
        world="fixture",
        step=0,
    )
    assert (
        Fraction(res_ext.enclosures["A"].lo) <= Fraction(0) <= Fraction(res_ext.enclosures["A"].hi)
    )
    assert (
        Fraction(res_ext.enclosures["B"].lo)
        <= Fraction(1, 2)
        <= Fraction(res_ext.enclosures["B"].hi)
    )
    assert res_ext.enclosures["A"].is_exact_one is False
    assert res_ext.enclosures["B"].is_exact_one is False


def test_m2_01_shortcut_eligibility_variants_and_complete_row_accounting() -> None:
    sens_ext = {
        ("A", "B"): lift_scalar(0.5),
        ("B", "A"): lift_scalar(0.5),
        ("A", "P"): lift_scalar(1.0),
    }
    cond_ext = compute_scc_condensation(("A", "B"), tuple(sens_ext.keys()))
    b_ab = {"A": lift_scalar(1.0), "B": lift_scalar(1.0)}

    # 3. External provider with proved-one finalized availability -> shortcut valid (2 rows)
    res_proved = solve_equilibrium(
        condensation=cond_ext,
        b_intervals=b_ab,
        edge_sensitivities=sens_ext,
        external_providers={"P": lift_scalar(1.0)},
        budget=BudgetTracker(w_max=50_000),
        world="fixture",
        step=0,
    )
    assert res_proved.charged_rows == 2
    assert res_proved.enclosures["A"].is_exact_one
    assert res_proved.enclosures["B"].is_exact_one

    # 4. Upstream DAG node with base 1.0 but reduced finalized availability (0.5) -> no shortcut
    cond_dag = compute_scc_condensation(
        ("A", "B", "P", "Q"),
        (("A", "B"), ("B", "A"), ("A", "P"), ("P", "Q")),
    )
    res_reduced = solve_equilibrium(
        condensation=cond_dag,
        b_intervals={
            "A": lift_scalar(1.0),
            "B": lift_scalar(1.0),
            "P": lift_scalar(1.0),
            "Q": lift_scalar(0.5),
        },
        edge_sensitivities={
            ("A", "B"): lift_scalar(0.5),
            ("B", "A"): lift_scalar(0.5),
            ("A", "P"): lift_scalar(1.0),
            ("P", "Q"): lift_scalar(1.0),
        },
        external_providers={},
        budget=BudgetTracker(w_max=50_000),
        world="fixture",
        step=0,
    )
    assert res_reduced.enclosures["A"].hi < 1.0
    assert res_reduced.enclosures["A"].is_exact_one is False

    # 5. External provider with upper endpoint 1.0 without exact-one proof -> no shortcut
    for ext_iv in (_unproved_iv(0.8, 1.0), _unproved_iv(1.0, 1.0)):
        res_unproved = solve_equilibrium(
            condensation=cond_ext,
            b_intervals=b_ab,
            edge_sensitivities=sens_ext,
            external_providers={"P": ext_iv},
            budget=BudgetTracker(w_max=50_000),
            world="fixture",
            step=0,
        )
        assert res_unproved.charged_rows > 2

    # 6. Zero-sensitivity external dependency -> shortcut valid (2 rows)
    sens_zero = {
        ("A", "B"): lift_scalar(0.5),
        ("B", "A"): lift_scalar(0.5),
        ("A", "P"): lift_scalar(0.0),
    }
    res_z = solve_equilibrium(
        condensation=compute_scc_condensation(("A", "B"), tuple(sens_zero.keys())),
        b_intervals=b_ab,
        edge_sensitivities=sens_zero,
        external_providers={"P": _unproved_iv(0.2, 0.2)},
        budget=BudgetTracker(w_max=50_000),
        world="fixture",
        step=0,
    )
    assert res_z.charged_rows == 2
    assert res_z.enclosures["A"].is_exact_one and res_z.enclosures["B"].is_exact_one

    # 7. Saturated internal SCC without external providers -> shortcut valid (2 rows)
    sens_sat = {("A", "B"): lift_scalar(0.5), ("B", "A"): lift_scalar(0.5)}
    res_sat = solve_equilibrium(
        condensation=compute_scc_condensation(("A", "B"), tuple(sens_sat.keys())),
        b_intervals=b_ab,
        edge_sensitivities=sens_sat,
        external_providers={},
        budget=BudgetTracker(w_max=50_000),
        world="fixture",
        step=0,
    )
    assert res_sat.charged_rows == 2

    # 8. Charge-before-evaluation & complete shortcut sweep when shortcut fails
    tracker = BudgetTracker(w_max=2)
    with pytest.raises(NumericalKernelError) as exc_budget:
        solve_equilibrium(
            condensation=cond_ext,
            b_intervals=b_ab,
            edge_sensitivities=sens_ext,
            external_providers={"P": lift_scalar(0.0)},
            budget=tracker,
            world="fixture",
            step=0,
        )
    assert exc_budget.value.reason_code == "BUDGET_EXHAUSTED"
    assert tracker.charged_rows == 2
    assert tracker.last_charged_fixture_row is not None
    assert tracker.last_charged_fixture_row.sweep_role == "shortcut"
    assert tracker.last_charged_fixture_row.resource_id == "B"


# ---------------------------------------------------------------------------
# M2-02: interval_min exact-one evidence
# ---------------------------------------------------------------------------


def test_m2_02_interval_min_exact_one_and_zero_rules() -> None:
    one = lift_scalar(1.0)
    two = lift_scalar(2.0)

    # Both argument orders for min(1, 2)
    m12 = interval_min(one, two)
    m21 = interval_min(two, one)
    assert (m12.lo, m12.hi, m12.is_exact_zero, m12.is_exact_one) == (1.0, 1.0, False, True)
    assert (m21.lo, m21.hi, m21.is_exact_zero, m21.is_exact_one) == (1.0, 1.0, False, True)

    # Both operands proved one
    m11 = interval_min(one, one)
    assert m11.is_exact_one is True

    # Proved-one against interval entirely >= 1.0
    m_above = interval_min(one, _unproved_iv(1.0, 2.0))
    assert (m_above.lo, m_above.hi, m_above.is_exact_one) == (1.0, 1.0, True)

    # Competing operand below one & interval crossing one
    assert interval_min(one, _unproved_iv(0.5, 2.0)).is_exact_one is False
    assert interval_min(one, _unproved_iv(0.5, 1.5)).is_exact_one is False

    # Unproved singleton-one operands
    assert interval_min(_unproved_iv(1.0, 1.0), two).is_exact_one is False
    assert interval_min(_unproved_iv(1.0, 1.0), _unproved_iv(1.0, 1.0)).is_exact_one is False

    # Existing exact-zero evidence rules
    mz = interval_min(lift_scalar(0.0), _unproved_iv(0.0, 2.0))
    assert (mz.lo, mz.hi, mz.is_exact_zero, mz.is_exact_one) == (0.0, 0.0, True, False)


# ---------------------------------------------------------------------------
# M2-03: compute_display_consequence typed validation & valid cases
# ---------------------------------------------------------------------------


def test_m2_03_compute_display_consequence_validation_and_valid_cases() -> None:
    # Non-finite endpoints in each argument
    for bad_args in [
        (math.nan, 1.0, 1.0, 1.0),
        (0.0, math.nan, 1.0, 1.0),
        (0.0, 1.0, math.nan, 1.0),
        (0.0, 1.0, 1.0, math.nan),
        (math.inf, math.inf, 1.0, 1.0),
        (0.0, math.inf, 1.0, 1.0),
        (0.0, 1.0, math.inf, math.inf),
        (0.0, 1.0, 1.0, math.inf),
        (-math.inf, 1.0, 1.0, 1.0),
        (0.0, 1.0, -math.inf, 1.0),
    ]:
        with pytest.raises(NumericalKernelError) as exc_nf:
            compute_display_consequence(*bad_args)
        assert exc_nf.value.reason_code == "ARITHMETIC_OVERFLOW"

    # Reversed / negative numerator and exposure endpoints
    for bad_ord in [
        (1.0, 0.5, 1.0, 1.0),
        (0.0, 1.0, 2.0, 1.0),
        (-0.1, 1.0, 1.0, 1.0),
        (0.0, 1.0, -1.0, 1.0),
    ]:
        with pytest.raises(NumericalKernelError) as exc_ord:
            compute_display_consequence(*bad_ord)
        assert exc_ord.value.reason_code == "EMPTY_INTERVAL"

    # Zero exposure
    with pytest.raises(NumericalKernelError) as exc_zero:
        compute_display_consequence(0.0, 1.0, 1.0, 0.0)
    assert exc_zero.value.reason_code == "EMPTY_INTERVAL"
    with pytest.raises(NumericalKernelError) as exc_div0:
        compute_display_consequence(0.0, 1.0, 0.0, 1.0)
    assert exc_div0.value.reason_code == "INVALID_DIVISION_DOMAIN"

    # Minimum positive subnormal exposure
    sub = 5e-324
    d_sub = compute_display_consequence(0.0, sub, sub, sub)
    assert (d_sub.lo, d_sub.hi) == (0.0, 1.0)

    # Valid zero numerator, singleton-one, and clipped upper quotient
    d0 = compute_display_consequence(0.0, 0.0, 1.0, 1.0)
    assert d0.is_exact_zero
    d1 = compute_display_consequence(1.0, 1.0, 1.0, 1.0)
    assert d1.is_exact_one
    d_clip = compute_display_consequence(0.0, 2.0, 1.0, 1.0)
    assert (d_clip.lo, d_clip.hi, d_clip.is_exact_one) == (0.0, 1.0, False)

    # Higher-level evaluate_exact_decision preserves classification
    assert evaluate_exact_decision(0.0, 1.0, 0.0, 0.0).status == "ZERO_BASELINE_EXPOSURE"
    assert evaluate_exact_decision(0.0, 1.0, 0.0, 1.0).status == "UNRESOLVED_DENOMINATOR"
    assert evaluate_exact_decision(3000.0, 3000.0, 60000.0, 60000.0).status == "CERTIFIED_HARMFUL"
    assert (
        evaluate_exact_decision(down(0.05), down(0.05), 1.0, 1.0).status == "CERTIFIED_NON_HARMFUL"
    )
    assert evaluate_exact_decision(0.04999, 0.05001, 1.0, 1.0).reason_code == "THRESHOLD_STRADDLE"
