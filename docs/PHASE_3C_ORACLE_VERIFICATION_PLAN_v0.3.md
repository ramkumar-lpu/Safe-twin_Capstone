# SAFE-TWIN — Phase 3C Ground-Truth Oracle Verification Plan v0.3

> **Date**: 2026-12-01  
> **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW` (No test implementation or execution authorized)  
> **Specification**: [SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.3.md](./SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.3.md)  
> **Supersedes (for review)**: `docs/PHASE_3C_ORACLE_VERIFICATION_PLAN_v0.2.md` (`v0.1` and `v0.2` preserved unmodified)

---

## 1. Preserved Quality & Acceptance Policies

- **Package Branch Coverage**: `>= 80%` aggregate separately for `safe_twin` and `safe_twin_research`.
- **Module Branch Coverage**: `>= 90%` for every new or modified Oracle and research contract module (including `oracle_scenario.py` hardening).
- **Static & Native Acceptance Gates**: `uv lock --check --offline`, `ruff format --check .`, `ruff check .`, `mypy` strict, `lint-imports --no-cache`, `test_packaging_isolation.py`, and independent fingerprinted native WSL acceptance.

---

## 2. Normative Verification Requirements (`OT-01`–`OT-09`)

| ID | Category | Required Verification Criteria (When Separately Authorized) |
|---|---|---|
| **OT-01** | **Arithmetic, Enclosures & Budget** | Independent exact `Fraction` references for primitive arithmetic (`+`, `-`, `*`, `/`, `abs`, `min`, `max`, `sum`, `width`, `intersect`); test exact zeros (`is_exact_zero`), exact ones (`is_exact_one`), signed zero (`-0.0 -> +0.0`), subnormals (`is_exact_zero=False`), nonfinite inputs, overflow guards, exact threshold neighbors (`1/20` vs binary64 `0.05` and `prev/next`), width boundary (`1/10,000`), all 30 fixtures, deterministic row charging, and budget boundaries `W_max - 1`, `W_max`, `W_max + 1` (plus partial baseline retention when intervention exhausts budget). |
| **OT-02** | **SCC Solver & Reference Agreement** | Independent $O(\|V\|+\|E\|)$ reverse-topological DAG reference and independent exact small-cycle optima (not LP feasibility alone); multi-SCC external interval propagation (Fixture 20); positive exact-GFP-at-$\mathbf{b}$ shortcut (Fixtures 9, 10) and negative shortcut when external `a_j` has `[lo < 1, hi == 1]`; residual containment $e \le R/\text{down}(1-L)$ without residual-only acceptance. |
| **OT-03** | **Keyed Replay & Vectors** | Establish nonsecret fixed test vectors during authorized implementation via an independent `hmac.new` + `int.from_bytes` reference script over fixed test keys (never fabricating vectors here and never deriving from seed `42`). Verify 8-field JSON bytes, cursor increments on rejected `randbelow` words, singleton/weighted/Bernoulli/shock consumption order, mask trial rejection & cursor resume, exhaustion at `4096` (`REPLAY_EXHAUSTED`), and invariance across iteration order and `PYTHONHASHSEED`. |
| **OT-04** | **Conditional Masks & Paired Invariance** | Verify `degraded, m>=2` conditional law $0.6^k 0.4^{m-k}/(1-0.6^m)$ (`m=2`: `1/4, 3/8, 3/8, 0`) via exact transform enumeration / preregistered distribution checks, all-zero acceptance, no all-ones retention, independence from $\delta_i$ given `state`, and identical shared `exogenous_shocks` / delays across divergent baseline vs. intervention schedules. |
| **OT-05** | **Action Matrix & Event Traces** | Complete 6-action $\times$ 3-state $\times$ generator-grid matrix + fixture fractional/overflow delays; timeout equality (`START`), `t=0/29/30` boundaries, degraded `m=1`, `FAILED` replica handling in rolling/non-rolling `RESTART`, rolling recovery-before-next-shutdown ties, `stopped` boot gate, `UPDATE` saturation counterexample ($C_{\text{eff}}=D=100, g=0.5 \to 62.5$), `SCALE` zero/down/up/`stopped` + $c_{\text{nom}}$ preservation, and all `DELETE_SERVICE` branches (`18f(i)–(iv)`). |
| **OT-06** | **Status-Discriminated Contracts & Adapter** | Test all 8 `OracleOutcomeStatus` variants and 8-stage precedence (including `INVALID_INPUT` typed ingress failure without fabricated IDs, baseline numerical failure before exposure, and partial baseline retention); verify required/forbidden/null fields, `decision_certificate` vs displayed enclosure, and `OracleScenario` legacy adapter rejection of unresolved/ambiguous mappings. |
| **OT-07** | **Bounded Intake & Provenance Tampering** | Construct and test maximum legitimate serialized input ($\le 9{,}000$ visits, $< 1\text{ MiB}$) and result ($\le 1{,}500$ visits); test canonical bytes, duplicate keys/IDs, narrow admission vs. fixture route distinction, unchecked `model_construct()` rejection, string/numeric/aggregate/depth/visit caps, and tamper rejection on `scenario_id`, `action_digest`, `exogenous_shocks_digest`, `canonical_latent_sha256`, `canonical_result_sha256`, and unauthenticated replay provenance. |
| **OT-08** | **Research Isolation (`F01`, `F12`)** | AST/import contracts (`safe_twin.*` and `scenarios.*` never import `oracle.*`; `oracle.*` never imports `safe_twin.evaluation.*`); `F01` record-level byte invariance; separate Phase 3D/3E tests for `F01` membership/ordering/publication invariance and `F12` process, storage, credential, and offline-only join isolation. |
| **OT-09** | **Sensitivity & Denominator Ledger** | Verify 11-bucket denominator ledger, zero-denominator `undefined` rates, preregistered sensitivity variants ($\tau_{\text{harm}} \in \{1/100, 1/40, 1/20, 1/10\}$, weights `(1,1,1,1)`, `(1,2,4,8)`, `(1,3,9,27)`, and preregistered attenuation forms), status transition counts, common certified subset overlap, and selection-bias disclosure without prevalence tuning. |
