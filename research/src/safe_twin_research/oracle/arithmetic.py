"""Provisional M2-A directed binary64 interval kernel, reducers, and exact Fraction decisions."""

from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass
from fractions import Fraction
from typing import Literal

from safe_twin_research.oracle.contracts import NumericalInterval

__all__ = [
    "ExactCertificateDecision",
    "NumericalKernelError",
    "NumericalReasonCode",
    "compute_display_consequence",
    "down",
    "evaluate_exact_decision",
    "gross_clip",
    "interval_abs",
    "interval_add",
    "interval_div",
    "interval_intersect",
    "interval_max",
    "interval_min",
    "interval_mul",
    "interval_sub",
    "interval_sum",
    "lift_scalar",
    "up",
]

NumericalReasonCode = Literal[
    "UNIT_BOUND_SCC",
    "BUDGET_EXHAUSTED",
    "EMPTY_INTERVAL",
    "ARITHMETIC_OVERFLOW",
    "INVALID_DIVISION_DOMAIN",
]

_HARMFUL_THRESHOLD = Fraction(1, 20)
_MAX_CERT_WIDTH = Fraction(1, 10_000)


class NumericalKernelError(ValueError):
    """Typed fail-closed numerical kernel exception carrying a §5/§7.15 reason_code."""

    def __init__(self, reason_code: NumericalReasonCode, detail: str) -> None:
        self.reason_code: NumericalReasonCode = reason_code
        self.detail: str = detail
        super().__init__(f"[{reason_code}] {detail}")


def _canon_zero(value: float) -> float:
    """Canonicalize -0.0 to +0.0 without altering genuine negative subnormals."""
    return 0.0 if value == 0.0 else value


def down(value: float) -> float:
    """Directed downward binary64 step via math.nextafter(value, -inf)."""
    if not math.isfinite(value):
        raise NumericalKernelError(
            "ARITHMETIC_OVERFLOW", f"Non-finite operand in down(): {value!r}"
        )
    rounded = math.nextafter(value, -math.inf)
    if not math.isfinite(rounded):
        raise NumericalKernelError(
            "ARITHMETIC_OVERFLOW", f"Overflow in down({value!r}) -> {rounded!r}"
        )
    return _canon_zero(rounded)


def up(value: float) -> float:
    """Directed upward binary64 step via math.nextafter(value, +inf)."""
    if not math.isfinite(value):
        raise NumericalKernelError("ARITHMETIC_OVERFLOW", f"Non-finite operand in up(): {value!r}")
    rounded = math.nextafter(value, math.inf)
    if not math.isfinite(rounded):
        raise NumericalKernelError(
            "ARITHMETIC_OVERFLOW", f"Overflow in up({value!r}) -> {rounded!r}"
        )
    return _canon_zero(rounded)


def _make_interval(
    lo: float, hi: float, *, is_exact_zero: bool = False, is_exact_one: bool = False
) -> NumericalInterval:
    if not (math.isfinite(lo) and math.isfinite(hi)):
        raise NumericalKernelError(
            "ARITHMETIC_OVERFLOW", f"Non-finite interval endpoints [{lo!r}, {hi!r}]"
        )
    c_lo = _canon_zero(lo)
    c_hi = _canon_zero(hi)
    if c_lo > c_hi:
        raise NumericalKernelError(
            "EMPTY_INTERVAL", f"Inverted interval endpoints [{c_lo!r}, {c_hi!r}]"
        )
    return NumericalInterval(
        schema_version="1.0.0",
        lo=c_lo,
        hi=c_hi,
        is_exact_zero=is_exact_zero,
        is_exact_one=is_exact_one,
    )


def lift_scalar(value: float) -> NumericalInterval:
    """Exact finite scalar lift preserving exact-zero and exact-one proof flags."""
    if type(value) is not float or not math.isfinite(value):
        raise NumericalKernelError(
            "ARITHMETIC_OVERFLOW", f"lift_scalar requires finite float, got {value!r}"
        )
    c_val = _canon_zero(value)
    if c_val == 0.0:
        return _make_interval(0.0, 0.0, is_exact_zero=True, is_exact_one=False)
    if c_val == 1.0:
        return _make_interval(1.0, 1.0, is_exact_zero=False, is_exact_one=True)
    return _make_interval(c_val, c_val, is_exact_zero=False, is_exact_one=False)


def interval_add(a: NumericalInterval, b: NumericalInterval) -> NumericalInterval:
    """Directed interval addition per Spec v0.8 §5.1."""
    if a.is_exact_zero and b.is_exact_zero:
        return lift_scalar(0.0)
    if a.is_exact_zero:
        return b
    if b.is_exact_zero:
        return a
    return _make_interval(down(a.lo + b.lo), up(a.hi + b.hi))


def interval_sub(a: NumericalInterval, b: NumericalInterval) -> NumericalInterval:
    """Directed interval subtraction per Spec v0.8 §5.1."""
    if a.is_exact_zero and b.is_exact_zero:
        return lift_scalar(0.0)
    if b.is_exact_zero:
        return a
    return _make_interval(down(a.lo - b.hi), up(a.hi - b.lo))


def interval_mul(a: NumericalInterval, b: NumericalInterval) -> NumericalInterval:
    """Directed 4-corner interval multiplication per Spec v0.8 §5.1."""
    if a.is_exact_zero or b.is_exact_zero:
        return lift_scalar(0.0)
    if a.is_exact_one:
        return b
    if b.is_exact_one:
        return a
    prods = (a.lo * b.lo, a.lo * b.hi, a.hi * b.lo, a.hi * b.hi)
    return _make_interval(down(min(prods)), up(max(prods)))


def interval_div(a: NumericalInterval, b: NumericalInterval) -> NumericalInterval:
    """Directed 4-corner interval division requiring strictly positive b.lo (§5.1)."""
    if b.lo <= 0.0:
        raise NumericalKernelError(
            "INVALID_DIVISION_DOMAIN",
            f"Division requires denominator lo > 0.0, got [{b.lo!r}, {b.hi!r}]",
        )
    if a.is_exact_zero:
        return lift_scalar(0.0)
    if b.is_exact_one:
        return a
    quots = (a.lo / b.lo, a.lo / b.hi, a.hi / b.lo, a.hi / b.hi)
    return _make_interval(down(min(quots)), up(max(quots)))


def interval_abs(a: NumericalInterval) -> NumericalInterval:
    """Exact interval absolute value per Spec v0.8 §5.1."""
    if a.is_exact_zero:
        return lift_scalar(0.0)
    if a.lo <= 0.0 <= a.hi:
        return _make_interval(0.0, max(-a.lo, a.hi))
    return _make_interval(min(abs(a.lo), abs(a.hi)), max(abs(a.lo), abs(a.hi)))


def interval_min(a: NumericalInterval, b: NumericalInterval) -> NumericalInterval:
    """Exact interval minimum per Spec v0.8 §5.1."""
    lo = min(a.lo, b.lo)
    hi = min(a.hi, b.hi)
    z = (lo == 0.0 and hi == 0.0) and (a.is_exact_zero or b.is_exact_zero)
    o = (lo == 1.0 and hi == 1.0) and (
        (a.is_exact_one and b.lo >= 1.0) or (b.is_exact_one and a.lo >= 1.0)
    )
    return _make_interval(lo, hi, is_exact_zero=z, is_exact_one=o)


def interval_max(a: NumericalInterval, b: NumericalInterval) -> NumericalInterval:
    """Exact interval maximum per Spec v0.8 §5.1."""
    lo = max(a.lo, b.lo)
    hi = max(a.hi, b.hi)
    z = a.is_exact_zero and b.is_exact_zero
    o = (lo == 1.0 and hi == 1.0) and (a.is_exact_one or b.is_exact_one)
    return _make_interval(lo, hi, is_exact_zero=z, is_exact_one=o)


def interval_sum(items: Iterable[NumericalInterval]) -> NumericalInterval:
    """Ordered left-to-right interval summation starting at proved zero (§5.1, §5.3)."""
    acc = lift_scalar(0.0)
    for item in items:
        acc = interval_add(acc, item)
    return acc


def interval_intersect(
    a: NumericalInterval,
    domain: Literal["unit_interval", "nonnegative", "signed"] | tuple[float, float],
) -> NumericalInterval:
    """Exact domain intersection preserving point proofs (§5.1)."""
    if domain == "unit_interval":
        d_lo, d_hi = 0.0, 1.0
    elif domain == "nonnegative":
        d_lo, d_hi = 0.0, math.inf
    elif domain == "signed":
        d_lo, d_hi = -math.inf, math.inf
    else:
        d_lo, d_hi = domain
        if d_lo > d_hi:
            raise NumericalKernelError(
                "EMPTY_INTERVAL", f"Invalid intersection domain [{d_lo!r}, {d_hi!r}]"
            )

    lo = max(a.lo, d_lo)
    hi = min(a.hi, d_hi)
    if lo > hi:
        raise NumericalKernelError(
            "EMPTY_INTERVAL",
            f"Empty intersection between [{a.lo!r}, {a.hi!r}] and [{d_lo!r}, {d_hi!r}]",
        )
    z = lo == 0.0 and hi == 0.0
    o = lo == 1.0 and hi == 1.0
    return _make_interval(lo, hi, is_exact_zero=z, is_exact_one=o)


def gross_clip(
    w0: NumericalInterval, w1: NumericalInterval, *, work_identity: bool = False
) -> NumericalInterval:
    """Non-negative gross-loss clipping per Spec v0.8 §5.1."""
    if work_identity or (w0.is_exact_zero and w1.is_exact_zero):
        return lift_scalar(0.0)
    diff = interval_sub(w0, w1)
    if diff.hi <= 0.0:
        return lift_scalar(0.0)
    return interval_intersect(interval_max(lift_scalar(0.0), diff), "nonnegative")


@dataclass(frozen=True, slots=True)
class ExactCertificateDecision:
    """Exact rational Fraction decision and shared display enclosure per Spec v0.8 §5.3."""

    status: Literal[
        "ZERO_BASELINE_EXPOSURE",
        "UNRESOLVED_DENOMINATOR",
        "UNRESOLVED_NUMERICAL",
        "CERTIFIED_HARMFUL",
        "CERTIFIED_NON_HARMFUL",
    ]
    reason_code: Literal[
        "NONE",
        "ZERO_EXPOSURE",
        "UNCERTAIN_DENOMINATOR",
        "WIDTH_AND_THRESHOLD_FAILED",
        "WIDTH_EXCEEDED",
        "THRESHOLD_STRADDLE",
    ]
    display_consequence: NumericalInterval | None
    certified_label: bool | None


def compute_display_consequence(
    n_lo: float, n_hi: float, e_lo: float, e_hi: float
) -> NumericalInterval:
    """Shared pre-capped display enclosure per Spec v0.8 §5.3."""
    if not (
        math.isfinite(n_lo) and math.isfinite(n_hi) and math.isfinite(e_lo) and math.isfinite(e_hi)
    ):
        raise NumericalKernelError(
            "ARITHMETIC_OVERFLOW", "Non-finite display consequence endpoints"
        )
    if n_lo < 0.0 or n_hi < n_lo or e_lo < 0.0 or e_hi < e_lo:
        raise NumericalKernelError(
            "EMPTY_INTERVAL", "Invalid display consequence endpoint ordering/domain"
        )
    if e_lo <= 0.0:
        raise NumericalKernelError(
            "INVALID_DIVISION_DOMAIN", f"Display requires e_lo > 0.0, got {e_lo!r}"
        )
    q_lo = Fraction(n_lo) / Fraction(e_hi)
    q_hi = min(Fraction(1), Fraction(n_hi) / Fraction(e_lo))
    if q_lo > q_hi:
        raise NumericalKernelError("EMPTY_INTERVAL", f"Inverted quotient bounds [{q_lo}, {q_hi}]")
    if q_lo == 0 and q_hi == 0:
        return lift_scalar(0.0)
    if q_lo == 1 and q_hi == 1:
        return lift_scalar(1.0)
    disp_hi = 1.0 if n_hi >= e_lo else min(1.0, up(n_hi / e_lo))
    disp_lo = max(0.0, down(n_lo / e_hi))
    return _make_interval(disp_lo, disp_hi, is_exact_zero=False, is_exact_one=False)


def evaluate_exact_decision(
    n_lo: float, n_hi: float, e_lo: float, e_hi: float
) -> ExactCertificateDecision:
    """Exact Fraction certificate decision and exposure classification per Spec v0.8 §5.3."""
    if not (
        math.isfinite(n_lo) and math.isfinite(n_hi) and math.isfinite(e_lo) and math.isfinite(e_hi)
    ):
        raise NumericalKernelError("ARITHMETIC_OVERFLOW", "Non-finite certificate endpoints")
    if n_lo < 0.0 or n_hi < n_lo or e_lo < 0.0 or e_hi < e_lo:
        raise NumericalKernelError("EMPTY_INTERVAL", "Invalid certificate endpoint ordering/domain")

    if e_hi == 0.0:
        return ExactCertificateDecision(
            status="ZERO_BASELINE_EXPOSURE",
            reason_code="ZERO_EXPOSURE",
            display_consequence=None,
            certified_label=None,
        )
    if e_lo == 0.0:
        return ExactCertificateDecision(
            status="UNRESOLVED_DENOMINATOR",
            reason_code="UNCERTAIN_DENOMINATOR",
            display_consequence=None,
            certified_label=None,
        )

    q_lo = Fraction(n_lo) / Fraction(e_hi)
    q_hi = min(Fraction(1), Fraction(n_hi) / Fraction(e_lo))
    if q_lo > q_hi:
        raise NumericalKernelError("EMPTY_INTERVAL", f"Inverted rational bounds [{q_lo}, {q_hi}]")

    width_ok = (q_hi - q_lo) <= _MAX_CERT_WIDTH
    harmful_ok = 20 * Fraction(n_lo) >= Fraction(e_hi)
    non_harmful_ok = 20 * Fraction(n_hi) < Fraction(e_lo)
    display = compute_display_consequence(n_lo, n_hi, e_lo, e_hi)

    if width_ok and harmful_ok:
        return ExactCertificateDecision(
            status="CERTIFIED_HARMFUL",
            reason_code="NONE",
            display_consequence=display,
            certified_label=True,
        )
    if width_ok and non_harmful_ok:
        return ExactCertificateDecision(
            status="CERTIFIED_NON_HARMFUL",
            reason_code="NONE",
            display_consequence=display,
            certified_label=False,
        )
    threshold_ok = harmful_ok or non_harmful_ok
    if not width_ok and not threshold_ok:
        reason: Literal["WIDTH_AND_THRESHOLD_FAILED", "WIDTH_EXCEEDED", "THRESHOLD_STRADDLE"] = (
            "WIDTH_AND_THRESHOLD_FAILED"
        )
    elif not width_ok:
        reason = "WIDTH_EXCEEDED"
    else:
        reason = "THRESHOLD_STRADDLE"
    return ExactCertificateDecision(
        status="UNRESOLVED_NUMERICAL",
        reason_code=reason,
        display_consequence=display,
        certified_label=None,
    )
