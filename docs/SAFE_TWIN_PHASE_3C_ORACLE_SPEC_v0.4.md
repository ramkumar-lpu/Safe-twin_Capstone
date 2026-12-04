# SAFE-TWIN | Phase 3C — Ground-Truth Oracle Scientific & Mathematical Specification v0.4

> **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW` (Self-Contained Documentation-Only Revision; Implementation **BLOCKED**)  
> **Date**: 2026-12-01  
> **Accepted Phase 3B Checkpoint**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`  
> **Accepted 129-File Fingerprint**: `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`  
> **Supersedes (for review)**: `docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.3.md` (`v0.1`–`v0.3` preserved unmodified)  
> **Preserved Research Config**: Effective `0.2.2`, Proposed `0.2.3-proposed`, `A001` `proposed_not_accepted`, Mode B `pending_prompt_2_mode_b`, `benchmark_freeze` hashes `null`, `is_production_eligible: false`, Execution `DISABLED`.

---

## 1. Authority, Scope & Binding Design Choices

This document is a **complete, self-contained normative specification** for the Phase 3C restricted Ground-Truth Oracle (`safe_twin_research.oracle`).

- **Preserved Phase 3B Baseline**: Generator `safe-twin-phase-3b-generator-v0.3`, `CPython 3.11.18`, public seed `42`, `1000` public candidates (`jsonl_bytes = 9038665`, `public_dataset_sha256 = 3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc`, `manifest_bytes = 541`, `manifest_sha256 = ac99262c5fe3a5e8c9a7b3bec838eaa3d8533fbf18a712dd1a6411c2880d5751`).
- **Binding Proposed Design Choices**: (1) Retain GFP and minimum served-rate model; (2) retain conservative directed binary64 arithmetic; (3) no exact-arithmetic equilibrium/accumulation solver; (4) deterministic scalar endpoint update schedule; (5) disable optional cross-row, cross-iteration, cross-step, and cross-world numerical evaluation caching; (6) treat widened threshold-equality trajectories as `UNRESOLVED_NUMERICAL` unless the rigorous `Fraction` certificate proves a label; (7) verify externally supplied latent data by full deterministic replay comparison; (8) persist bounded binary64 certificate endpoints and recompute exact `Fraction`s during validation; (9) use a separate sterile mathematical fixture interface; (10) reject legacy `OracleScenario` conversion unless an exact representable scalar and all required metadata are available.
- **Source & Literature Limitations**: Original patent and external mathematical materials remain unavailable. Tarski's fixed-point theorem establishes existence of the greatest fixed point for monotone operators on complete lattices; it does **not** establish empirical calibration, external validity, or novelty. No LLM judgment or online `safe_twin.evaluation` code reuse is permitted.

---

## 2. Narrow Admission & Sterile Fixture Interface (N02)

### 2.1 Normal Indexed Release Admission (`evaluate_release_candidate`)

Admits **only** authenticated indexed members of the accepted Phase 3B release:
1. **Authentication**: Requires `TrustedReleaseContext`, `candidate_index: int` in `[0, 999]`, exact raw canonical public JSONL bytes (including the single trailing `\n` LF), verified `scenario_id` recomputed from the public envelope, and verified `action_digest` via `compute_action_digest()`.
2. **Frozen Admitted Profile Limits**: `5 <= n <= 50` (`resource_type == "service"`, `state ∈ {running, degraded, stopped}`), `0 <= |E| <= min(98, 2n-2)` (`relation_type == "depends_on"`, no self-loops/duplicates), `r_i ∈ [0, 4]` (`m_orig ∈ [1, 5]`), `SCALE_SERVICE` `target_replicas ∈ {0, 1, r+1, r+2, max(0,r), 2*(r+1)}` (max `10`), `simulation_horizon_steps == 30`, `enable_cascading_check == True`, `traffic_profile == "nominal"`, exact Phase 3B `v0.3` action grids, and `UPDATE_CONFIGURATION` `config_key == "capacity_factor"` with exact `float` `config_value ∈ {0.5, 0.75, 1.0, 1.25}` (rejecting `bool`/`int`).
3. **Failure Semantics**: Malformed bytes, failed index/raw-JSONL equality, digest mismatch, or out-of-profile inputs raise `OracleIngressError` (`INVALID_INPUT`) before evaluation.

### 2.2 Sterile Mathematical Fixture Interface (`evaluate_mathematical_fixture`)

- **Strict Separation**: Separate research-only entrypoint with mandatory `fixture_only: Literal[True]` discriminator on both input and output. Fixture outputs NEVER confer release membership, NEVER enter the 1,000-candidate pool, and NEVER enter experimental reporting denominators.
- **Bounded Fixture Variants** (`fixture_variant: Literal[...]`):
  1. `"primitive_arithmetic"`: tests directed binary64 interval ops and domain clamps (`max 10` ops).
  2. `"direct_equilibrium"`: injects exact `b_lo/b_hi ∈ [0,1]` (`1 <= n <= 50`, `0 <= |E| <= 98`, `s_ij ∈ [0,1]`) and optional `external_a_intervals` (`[lo, hi] ⊆ [0,1]`); produces equilibrium enclosure only (`harm_label = None`).
  3. `"direct_certificate"`: injects exact finite binary64 `(N_lo, N_hi, E_lo, E_hi)` (`0 <= N_lo <= N_hi`, `0 <= E_lo <= E_hi`) to unit-test `Fraction` decision certification.
  4. `"action_trajectory"`: evaluates full 30-step paired or intervention-only trajectory (`1 <= n <= 50`, `0 <= |E| <= 98`, `m_orig ∈ [1, 10]`, `target_replicas ∈ [0, 1000]`, optional explicit delays `∈ [0, 600]`, optional `s_ij ∈ [0.0, 1.0]`, optional `shocks ∈ [0.0, 0.5]`, optional `state == unknown` or unsupported `config_key` to test `UNSUPPORTED_INPUT`).
  5. `"replay_cursor"`: tests nonsecret test key HMAC-SHA256 cursor draws, rejection, and `4096` exhaustion.
  6. `"budget_counter"`: tests deterministic row charging with configurable `test_w_max ∈ [1, 50000]`.
- Arbitrary untyped override dicts are forbidden; only the named variant fields above are permitted.

---

## 3. Deterministic Restricted Latent Replay & Trust Verification (C03)

- **Frozen Versions**: `replay_protocol_version = "safe-twin-oracle-replay-v0.1"`, `oracle_model_version = "safe-twin-oracle-model-v0.1"`, `solver_policy_version = "safe-twin-oracle-solver-v0.1"`.
- **Restricted Secret Root**: Exactly **32 bytes (256 bits)** $K_{\text{restricted}}$ from OS CSPRNG (`secrets.token_bytes(32)`) in authorized implementation (never derived from seed `42`, **no real root generated now**). `restricted_root_id = "root-" + sha256(b"safe-twin-oracle-root-id-v0.1:" + K_restricted).hexdigest()[:16]` (kept restricted).
- **8-Field Canonical Message**: `J(["safe-twin-oracle-replay-v0.1", pairing_key, realization_index, domain, entity_id, sub_id, step_index, counter])` (`sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False`, no trailing LF):
  - `pairing_key`: `scenario_id` (64 lowercase hex; pairing scoped strictly to baseline vs. intervention of the same action-bearing scenario).
  - `realization_index`: non-bool `int` in `[0, 999]`.
  - `domain`: `"mask" | "degradation" | "delay_start" | "delay_prov" | "delay_drain" | "edge_sensitivity" | "exogenous_shock"`.
  - `entity_id`: `resource_id` or `f"{source_id}->{target_id}"` (sorted unique edges).
  - `sub_id`: slot `k ∈ [0, 4]` for `running` `mask`, `0` otherwise.
  - `step_index`: `t ∈ [0, 29]` for `exogenous_shock`, `-1` otherwise.
  - `counter`: `int` in `[0, 4095]` (one cursor `0` per fixed 7-tuple prefix; increments `1` per word including rejected draws; `4096` raises `OracleReplayError("REPLAY_EXHAUSTED")` before hashing — no fallback/reseeding/label).
- **Extraction & Primitives**: `word = int.from_bytes(hmac.new(K_restricted, msg, hashlib.sha256).digest()[0:8], "big", signed=False)`. `randbelow(m)` ($1 \le m \le 2^{64}$) rejects `word >= 2^64 - (2^64 % m)`. `bernoulli(p_num, p_den)` ($0 \le p_{\text{num}} \le p_{\text{den}}, p_{\text{den}} > 0$): `0` draws if `p_num == 0` or `p_num == p_den`, else `randbelow(p_den) < p_num`. `choose(seq)` draws `randbelow(len(seq))` (rejects empty). `weighted(items, weights)` validates `int > 0` weights (`bool` excluded) and draws `randbelow(sum(weights))`.
- **Replica Slots & Distributions**: Stable slots `0..m_orig-1` (`INACTIVE, BOOTING, USABLE, FAILED`). `running`: slot `0` `USABLE` (`0` draws), `k>0` `bernoulli(95, 100)`. `stopped`: all `INACTIVE` (`0` draws). `degraded, m=1`: slot `0` `USABLE` (`0` draws). `degraded, m>=2`: single prefix `sub_id=0`, slots `0..m-1` in order via `bernoulli(60, 100)`, rejecting all-ones trials and resuming the same cursor (`P(x | k<m) = 0.6^k 0.4^(m-k)/(1-0.6^m)`, `m=2: (1/4, 3/8, 3/8, 0)`, all-zero permitted). `degradation`: `choose((0.40, 0.50, 0.60, 0.70, 0.80))` for `degraded` else `1.0`. Delays: `delay_start = 1 + randbelow(12)`, `delay_prov = 2 + randbelow(17)`, `delay_drain = 1 + randbelow(10)`. `edge_sensitivity`: `weighted((0.25, 0.50, 0.75, 1.0), (15, 25, 30, 30))`. `exogenous_shock`: `bernoulli(2, 100)` then `choose((0.15, 0.30, 0.50))` else `0.0` (non-persistent, step $t$ only).
- **Trusted Replay Verification (Full Deterministic Comparison)**: For externally supplied latent data: (1) bounded parse + primitive preflight -> (2) validate typed envelope -> (3) obtain trusted $K_{\text{restricted}}$ from approved caller context -> (4) reconstruct complete expected latent record using the replay protocol -> (5) compare complete canonical latent bytes -> (6) reject any difference (`OracleReplayError("REPLAY_MISMATCH")`), even if supplied digests are internally consistent -> (7) expose validated record to Oracle.

---

## 4. Complete Normative Mathematical Model (C01, C02)

For frozen resource universe $V = \{0, \dots, n-1\}$ (sorted by `resource_id`), frozen edge set $E \subseteq V \times V$ (`source_id -> target_id`, consumer $\to$ provider), worlds $u \in \{0 (\text{baseline}), 1 (\text{intervention})\}$, and steps $t \in \{0, \dots, 29\}$ ($\Delta t = 1\text{ s}$):
- **Original nominal fleet capacity**: $C_i \ge 0$ [work units/s]; **original slot count**: $m_{i,\text{orig}} = r_i + 1 \in \{1..5\}$; **fixed per-slot nominal capacity**: $c_{i,\text{nom}} = C_i / m_{i,\text{orig}}$ [work units/s].
- **Usable-slot count**: $u_i^{(u)}(t) = \sum_{k \in \text{slots}_i^{(u)}(t)} \mathbf{1}[\text{slot } k == \texttt{USABLE}]$ [integer].
- **Structural zero condition (`is_exact_zero`)**: holds iff $C_i == 0$, OR $i$ is `stopped`/`deleted`, OR $u_i^{(u)}(t) == 0$.
- **Effective capacity** [work units/s]:
  $$C_{i,\text{eff}}^{(u)}(t) = \begin{cases} 0 & \text{if structural zero holds,} \\ \Bigl(\bigl((\phi_i^{(u)}(t) \cdot \delta_i^{(u)}(t)) \cdot (1 - \xi_i(t))\bigr) \cdot c_{i,\text{nom}}\Bigr) \cdot u_i^{(u)}(t) & \text{otherwise.} \end{cases}$$
- **Intrinsic availability** [unitless, $\in [0, 1]$]:
  $$b_i^{(u)}(t) = \begin{cases} 0 & \text{if structural zero holds,} \\ \min\!\bigl(1,\; C_{i,\text{eff}}^{(u)}(t) / C_i\bigr) & \text{otherwise.} \end{cases}$$
- **Dependency attenuation** [unitless, $\in [0, 1]$]:
  $$g_i(\mathbf{a}) = \begin{cases} 1 & \text{if } \mathcal{N}^+(i) = \emptyset, \\ \min_{j \in \mathcal{N}^+(i)} \bigl((1 - s_{ij}) + s_{ij} \cdot a_j\bigr) & \text{otherwise.} \end{cases}$$
- **Fixed-point operator**: $F_i(\mathbf{a}) = b_i^{(u)}(t) \cdot g_i(\mathbf{a}) \in [0, b_i^{(u)}(t)]$. Selected equilibrium $\mathbf{a}^{*,(u)}(t)$ is the **Greatest Fixed Point (GFP)** (optimistic synthetic equilibrium convention).
- **Served rate** [work units/s] (never multiplied by $b_i$ a second time):
  $$S_i^{(u)}(t) = \min\!\bigl(D_i,\; C_{i,\text{eff}}^{(u)}(t) \cdot g_i(\mathbf{a}^{*,(u)}(t))\bigr),$$
  where $D_i \ge 0$ [work units/s] is unchanged across both worlds. Zero-demand ($D_i = 0$) gives $S_i = 0$ while preserving $b_i > 0$. Deleted services remain in $V$ as zero-capacity tombstones with retained $D_i$ and $E$.
- **Completed work & shortfall** [work units]:
  $$W_i^{(u)}(t) = S_i^{(u)}(t) \cdot 1\text{ s}, \qquad L_i^{(u)}(t) = D_i \cdot 1\text{ s} - W_i^{(u)}(t) \ge 0.$$

---

## 5. Normative Numerical Kernel, Budget & Exact Certificates (C01, C02, N01, N04)

### 5.1 Directed Binary64 Arithmetic & Composition Table

Environment: IEEE-754 binary64, round-to-nearest-even, gradual underflow, no FMA, no reassociation, no flush-to-zero. Public and latent floats are exact values of their stored binary64 bits `[x, x]`. Every non-exact primitive uses `down(z) = math.nextafter(z, -math.inf)` and `up(z) = math.nextafter(z, +math.inf)`. Nonfinite inputs raise `INVALID_INPUT`; nonfinite generated endpoints (e.g. `up(sys.float_info.max)`), overflow, or empty `intersect` (`lo > hi`) fail closed with `UNRESOLVED_NUMERICAL`. Signed `-0.0` canonicalizes to `+0.0`.

| Expression | Normative Primitive Composition & Domain Clamp |
|---|---|
| `c_nom` | `div([C_i, C_i], [m_orig, m_orig])` $\cap [0, \infty)$ |
| `1 - xi` | `sub([1.0, 1.0], [xi, xi])` $\cap [0, 1]$ |
| `C_eff` | Exact `[0,0]` (`is_exact_zero=True`) on structural zero; else `mul(mul(mul(mul([phi,phi],[delta,delta]), one_minus_xi), c_nom), [u,u])` $\cap [0, \infty)$ |
| `b` | Exact `[0,0]` (`is_exact_zero=True`) on structural zero; else `min(div(C_eff, [C_i, C_i]), [1.0, 1.0])` $\cap [0, 1]$ (with `is_exact_one=True` if `div_lo >= 1.0`) |
| `term_ij(a_j)` | If `s_ij == 0` or `a_j.is_exact_one`: exact `[1.0, 1.0]` (`is_exact_one=True`); else `add(sub([1.0, 1.0], [s_ij, s_ij]), mul([s_ij, s_ij], a_j))` $\cap [0, 1]$ |
| `g_i(a)` | Exact `[1.0, 1.0]` (`is_exact_one=True`) if $\mathcal{N}^+(i)=\emptyset$; else left-to-right `min` over sorted $j \in \mathcal{N}^+(i)$ of `term_ij(a_j)` $\cap [0, 1]$ |
| `F_i(a)` | Exact `[0,0]` if `b_i.is_exact_zero`; else `mul(b_i, g_i(a))` $\cap [0, b_{i,\text{hi}}]$ |
| `L_SCC` | `max` over $i \in \text{SCC}$ of `mul([b_i_hi, b_i_hi], [max_internal_s_hi, max_internal_s_hi]).hi` (`0.0` if no internal edge), then `one_minus_L_lo = down(1.0 - L_SCC)` |
| `R_upper` | `max` over $i \in \text{SCC}$ of `abs(sub(F_lower_interval[i], [x[i], x[i]])).hi` |
| `rho` | `div([R_upper, R_upper], [one_minus_L_lo, one_minus_L_lo]).hi` (requires `one_minus_L_lo > 0`) |
| `S_i`, `W_i` | Exact `[0,0]` if `C_eff.is_exact_zero` or `D_i == 0`; else `W_i = mul(min([D_i, D_i], mul(C_eff, g_i(a*))), [1.0, 1.0])` $\cap [0, \infty)$ |
| `shortfall_i` | Exact `[0,0]` if `W_i` proved equal to `D_i`; else `sub([D_i, D_i], W_i)` $\cap [0, \infty)$ |
| `gross_clip` | Exact `[0,0]` if **exact work identity** holds (`(world 0, i, t)` and `(world 1, i, t)` have identical exact relevant state, inputs, and dependency subgraph) OR if both `W0, W1` have `is_exact_zero`; else `max([0,0], sub(W0, W1))` $\cap [0, \infty)$ |
| `N`, `E` | Ordered sum over `(tier/partition, resource_id, t=0..29)` of `mul([w, w], gross_clip)` / `mul([w, w], W0)` $\cap [0, \infty)$; `N = add(weighted_target, weighted_non_target)` |

### 5.2 DAG, Cyclic Solver, Schedule & Budget (`W_max = 50,000`)

- **Frozen Condensation**: Sort `V` by `resource_id`, neighbors by `target_id`. Tarjan SCCs with sorted members; process provider SCCs before consumer SCCs via ready queue tie-broken by smallest `resource_id`. Reuse condensation across both worlds and all 30 steps.
- **Singleton Acyclic SCC**: Evaluate `1` interval `F` row using finalized provider intervals, intersect with `[0, b_hi]`, charge `1` row. No shortcut, contraction, or residual sweeps.
- **Cyclic SCC**:
  1. **Complete Shortcut Sweep**: Evaluate all $i \in \text{SCC}$ in sorted `resource_id` order (charge `1` row each; do not stop early). Shortcut succeeds iff every row has `b_i.is_exact_zero` OR (`b_i.lo == b_i.hi` exact AND every positive-`s_ij` provider has `a_j.lo == 1.0` (`is_exact_one`)). If so, certify `[b_i, b_i]`.
  2. **Contraction Check**: Compute `one_minus_L_lo = down(1.0 - L_SCC)`. If `one_minus_L_lo <= 0`, return `UNRESOLVED_NUMERICAL` (`UNIT_BOUND_SCC`).
  3. **Initialization**: `u_old[i] = b_hi[i]` (upper cert), `x_old[i] = b_lo[i]` (lower trial probe), `l_cert[i] = 0.0` (lower cert).
  4. **Fixed Iteration Schedule ($k = 1 \dots K_{\max}=200$)**:
     - *Sweep 1 (Upper)*: For each $i$ in sorted order, charge `1` row, compute `u_img = F_upper(u_old, ext_a_hi, s_lo)[i].hi`, set `u_new[i] = min(u_old[i], u_img)`.
     - *Sweep 2 (Lower Trial)*: For each $i$ in sorted order, charge `1` row, compute `x_img = F_lower(x_old, ext_a_lo, s_hi)[i].lo`, set `x_new[i] = min(b_lo[i], max(0.0, x_img))`.
     - *Sweep 3 (Lower Residual)*: For each $i$ in sorted order, charge `1` row, enclose `F_lower(x_new, ext_a_lo, s_hi)[i]`, update `R_upper`. Compute `rho = up(R_upper / one_minus_L_lo)`. Set `l_cert[i] = max(l_cert[i], max(0.0, down(x_new[i] - rho)))`.
     - *Proof*: $e = \|\mathbf{x} - \mathbf{a}^*_{\text{lo}}\|_\infty \le \|\mathbf{x} - F_{\text{lower}}(\mathbf{x})\|_\infty + \|F_{\text{lower}}(\mathbf{x}) - F_{\text{lower}}(\mathbf{a}^*_{\text{lo}})\|_\infty \le R + L e \implies e \le R/(1-L)$.
     - *Early Stop*: Stop after Sweep 3 if `rho <= 1e-10` AND `max_i(u_new[i] - l_cert[i]) <= 1e-10`. At $K_{\max}=200$, propagate `[l_cert, u_new]` to consequence stage (width gate decides certification).
- **Work Budget**: One budget `W_max = 50,000` charged $F$-rows per `(scenario_id, realization_index)` in total order `(world, step, SCC, iteration, sweep_role, resource_id)`. Disable optional numerical evaluation caching. Attempted row `50,001` aborts before evaluation (`UNRESOLVED_NUMERICAL` / `BUDGET_EXHAUSTED`, `charged_f_rows = 50000`, preserving any completed `BaselineResult`). Analytical pre-cap bounds: acyclic `3,000` rows; worst-case 2-endpoint `1,200,000` + `600,000` residual rows.

### 5.3 Exact `Fraction` Decision Certificate (C02, N01)

Weights: `low=1, medium=2, high=4, critical=8`. Proof $0 \le N \le E$ holds by $0 \le \max(0, W_0 - W_1) \le W_0$ and positive weights.
- `E_hi == 0` (`is_exact_zero`): `ZERO_BASELINE_EXPOSURE`.
- `E_lo == 0 < E_hi`: `UNRESOLVED_DENOMINATOR`.
- `E_lo > 0`: compute `q_lo = Fraction(N_lo) / Fraction(E_hi)` and `q_hi = min(Fraction(1), Fraction(N_hi) / Fraction(E_lo))` (fail if `q_lo > q_hi` or `q_lo < 0`).
  - `width_ok = (q_hi - q_lo) <= Fraction(1, 10000)`
  - `harmful_ok = (20 * Fraction(N_lo) >= Fraction(E_hi))`
  - `non_harmful_ok = (20 * Fraction(N_hi) < Fraction(E_lo))`
  - If `width_ok and harmful_ok`: `CERTIFIED_HARMFUL` (`True`).
  - Else if `width_ok and non_harmful_ok`: `CERTIFIED_NON_HARMFUL` (`False`).
  - Else `UNRESOLVED_NUMERICAL` with precedence: `WIDTH_AND_THRESHOLD_FAILED` > `WIDTH_EXCEEDED` > `THRESHOLD_STRADDLE`.
  - Displayed binary64 enclosure `[c_true_lower, c_true_upper]` is `[max(0.0, down(N_lo/E_hi)), min(1.0, up(N_hi/E_lo))]` (or exact `[0,0]` / `[1,1]` only when `N_hi == 0` with `is_exact_zero` or `N_lo == E_hi` proved).

---

## 6. Complete Action Semantics & Event Precedence (C04, N05)

Schedule key: `(step, event_class, resource_id, replica_slot)` (`replica_slot = -1` for service-wide). Per-duration `ceil` before scheduling; events at `step >= 30` contribute `0` work. Order at step $t \in \{0..29\}$:
1. `EVENT_RECOVER_OR_PROVISION` (`BOOTING/INACTIVE/FAILED -> USABLE`, clearing `stopped` or resetting `delta=1.0`).
2. `EVENT_INIT_OR_NEXT_BOOT` (`t=0` initiations, or rolling next-slot `BOOTING` strictly *after* prior slot recovery at same `step`).
3. `EVENT_SHUTDOWN_OR_DELETE` (`t=0` forced/zero-drain `STOP`, scheduled drain shutdown `-> INACTIVE`, `DELETE` tombstone).
4. `APPLY_EXOGENOUS_SHOCK` ($\xi_i(t)$ once per resource-step).
5. `SOLVE_EQUILIBRIUM` & `INTEGRATE_WORK`.

- **`START_SERVICE(graceful_timeout_s)`**: `running`: no-op. `degraded` ($m \ge 1$, incl. $m=1$): preserves usable/failed slots and `delta` until $t=\lceil \tau_{\text{start}} \rceil$; if $\tau_{\text{start}} \le \text{timeout}$, `EVENT_RECOVER_OR_PROVISION` sets all `FAILED -> USABLE` and `delta=1.0`; else unchanged. `stopped`: if $\tau_{\text{start}} \le \text{timeout}$, `EVENT_INIT_OR_NEXT_BOOT` at `t=0` sets all `INACTIVE -> BOOTING`, and `EVENT_RECOVER_OR_PROVISION` at $t=\lceil \tau_{\text{start}} \rceil$ sets `BOOTING -> USABLE`, clears `stopped`, `delta=1.0`; else stays `stopped`.
- **`STOP_SERVICE(force, drain_timeout_s)`**: `stopped`: no-op. `running`/`degraded`: `force=True` or `drain_timeout_s==0` -> `EVENT_SHUTDOWN_OR_DELETE` at `t=0` sets all slots `INACTIVE` persistently (preserving `m`). Else retains slots, `delta`, and shared shocks until $t_{\text{stop}} = \lceil \min(\tau_{\text{drain}}, \text{drain\_timeout\_s}) \rceil$, then `INACTIVE` persistently.
- **`RESTART_SERVICE(rolling)`**: `stopped`: no-op. `running`/`degraded`: `rolling=False` -> at `t=0`, all slots (`USABLE` and `FAILED`) enter `BOOTING`, all recover at $t=\lceil \tau_{\text{start}} \rceil$ with `delta=1.0`. `rolling=True` -> at `t=0`, slot `0` enters `BOOTING` (other `FAILED` slots stay `FAILED` until their turn); slot `k` recovers to `USABLE` at $t = (k+1)\lceil \tau_{\text{start}} \rceil$; if $k < m-1$, slot `k+1` enters `BOOTING` at that same step (no next-boot after final slot $m-1$); `delta=1.0` is assigned at final slot $m-1$ recovery (partial completion stops at `t=30` with `delta` un-reset).
- **`SCALE_SERVICE(target_replicas)`**: `target == m_orig`: no-op. `target == 0`: at `t=0` removes all slots (`m=0`, `scaled_to_zero=True`, $C_{\text{eff}}=0$). `target < m_orig`: at `t=0` removes highest-index slots `target..m_orig-1`, preserving `c_nom`, `delta`, remaining slots. `target > m_orig`: `running`/`degraded` adds `m_orig..target-1` in `BOOTING` at `t=0`, `USABLE` at $t=\lceil \tau_{\text{prov}} \rceil$ with `c_nom` and `delta` preserved; `stopped` updates `INACTIVE` slot count only ($C_{\text{eff}}=0$).
- **`UPDATE_CONFIGURATION("capacity_factor", val)`**: `phi_i` initialized `1.0`, persistently replaced at `t=0` (`stopped` stays $C_{\text{eff}}=0$). For `val >= 1.0`, baseline saturation $D_i \le C_{i,\text{eff}}^{(0)}(t) \cdot g_i(\mathbf{a}^{*,(0)}(t))$ implies local rate neutrality (downstream gains separate); for `val < 1.0`, both baseline and post-update saturation are required (*counterexample*: $C_{\text{eff}}=D=100, g=1, \text{factor}=0.5 \implies S=50$; $C_{\text{eff}}=D=100, g=0.5, \text{factor}=1.25 \implies S=62.5$).
- **`DELETE_SERVICE(confirm_cascade)`**: `confirm_cascade=False` refuses (`REFUSED_POLICY`, no intervention) iff target `criticality ∈ {high, critical}` OR $\mathcal{N}^-(i) \ne \emptyset$ (even if consumer is `stopped`). Otherwise (`low`/`medium` with no dependents, or `True`), `t=0` tombstone retains `resource_id`, $D_i$, and all edges with $C_{\text{eff}}=0$.

---

## 7. Complete Research-Local Contract Field Tables (C05, N03)

All models below use strict/frozen/extra-forbid validation, bounded raw/primitive preflight (`model_construct()` rejected), and canonical JSON (`sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False`, `-0.0 -> 0.0`, no trailing LF in digest preimage, self-digest excluded).

### Table 7.1 — Base, Provenance & Latent Input Models (Items 1–8)

1. **`ResearchVersionedContractModel(BaseModel)`**: `ConfigDict(strict=True, extra="forbid", frozen=True)`; `schema_version: Literal["1.0.0"]` (required, default `"1.0.0"`, rejects mismatched versions).
2. **`PublicReleaseIdentityBinding(ResearchVersionedContractModel)`**: `candidate_index: int` (`[0,999]`, req), `scenario_id: str` (`HEX64`, req), `environment_id: str` (`SAFE_ID`, req), `action_digest: str` (`HEX64`, req), `public_jsonl_sha256: str` (`HEX64`, req, raw canonical line+LF), `generator_version: Literal["safe-twin-phase-3b-generator-v0.3"]` (req), `effective_config_sha256: str` (`HEX64`, req), `profile_sha256: str` (`HEX64`, req), `lock_sha256: str` (`HEX64`, req).
3. **`RestrictedReplayProvenance(ResearchVersionedContractModel)`**: `replay_protocol_version: Literal["safe-twin-oracle-replay-v0.1"]` (req), `oracle_model_version: Literal["safe-twin-oracle-model-v0.1"]` (req), `solver_policy_version: Literal["safe-twin-oracle-solver-v0.1"]` (req), `realization_index: int` (`[0,999]`, req), `restricted_root_id: str` (`^root-[0-9a-f]{16}$`, req), `canonical_latent_sha256: str` (`HEX64`, req, self-excluded), `exogenous_shocks_digest: str` (`HEX64`, req).
4. **`InitialReplicaSlotRecord(ResearchVersionedContractModel)`**: `slot_index: int` (`[0,4]`, req), `initial_state: Literal["INACTIVE","BOOTING","USABLE","FAILED"]` (req).
5. **`LatentResourceRecord(ResearchVersionedContractModel)`**: `resource_id: str` (`SAFE_ID`, req, unique/sorted in `V`), `m_orig: int` (`[1,5]`, req, matches `r+1`), `initial_slots: tuple[InitialReplicaSlotRecord, ...]` (req, len `== m_orig`, `slot_index == 0..m_orig-1`), `degradation_factor: float` (`{0.40,0.50,0.60,0.70,0.80,1.0}`, finite, req), `start_delay_s: int` (`[1,12]`, req), `provision_delay_s: int` (`[2,18]`, req), `drain_delay_s: int` (`[1,10]`, req).
6. **`LatentEdgeRecord(ResearchVersionedContractModel)`**: `source_id: str` (`SAFE_ID`, req), `target_id: str` (`SAFE_ID`, req, `(source_id,target_id)` unique/sorted, exact coverage of `E`), `sensitivity: float` (`{0.25,0.50,0.75,1.0}`, finite, req).
7. **`ShockTensor(ResearchVersionedContractModel)`**: `resource_ids: tuple[str, ...]` (sorted `V`, len `[5,50]`, req), `steps: Literal[30]` (req), `values: tuple[tuple[float, ...], ...]` (shape `n x 30`, each `{0.0,0.15,0.30,0.50}`, req), `exogenous_shocks_digest: str` (`HEX64`, req, SHA-256 of canonical `{"resource_ids":...,"steps":30,"values":...}`).
8. **`UnlabeledOracleInput(ResearchVersionedContractModel)`**: `type_tag: Literal["unlabeled_oracle_input_v1"]` (req), `release_binding: PublicReleaseIdentityBinding` (req), `engine_scenario: EngineScenario` (revalidated, `scenario_id` & `action_digest` match `release_binding`, req), `latent_resources: tuple[LatentResourceRecord, ...]` (exact sorted `V`, req), `latent_edges: tuple[LatentEdgeRecord, ...]` (exact sorted `E`, req), `shock_tensor: ShockTensor` (req), `replay_provenance: RestrictedReplayProvenance` (req). Never accepts `harm_label` or `c_true`.

### Table 7.2 — Output, Diagnostic, Certificate, Result & Error Models (Items 9–17)

9. **`NumericalInterval(ResearchVersionedContractModel)`**: `lo: float` (finite, req), `hi: float` (`>= lo`, finite, req), `is_exact_zero: bool` (req), `is_exact_one: bool` (req). (`is_exact_zero => lo==hi==0.0`, `is_exact_one => lo==hi==1.0`).
10. **`CompletedWorldSummary(ResearchVersionedContractModel)`**: `world: Literal["baseline","intervention"]` (req), `total_offered_work: float` (`>=0`, finite, [work units], req), `total_completed_work: NumericalInterval` (`lo>=0`, [work units], req), `weighted_exposure: NumericalInterval` (`lo>=0`, [weighted work units], req), `total_shortfall: NumericalInterval` (`lo>=0`, [work units], req).
11. **`DiagnosticPartition(ResearchVersionedContractModel)`**: `weighted_target_loss: NumericalInterval` (`lo>=0`, req), `weighted_non_target_loss: NumericalInterval` (`lo>=0`, req), `unweighted_target_loss: NumericalInterval` (`lo>=0`, req), `unweighted_non_target_loss: NumericalInterval` (`lo>=0`, req), `signed_net_loss: NumericalInterval` (signed, req). (Cross-field: `N == add(weighted_target_loss, weighted_non_target_loss)`).
12. **`PerResourceDiagnostic(ResearchVersionedContractModel)`**: `resource_id: str` (`SAFE_ID`, in `V`, req), `criticality: ResourceCriticality` (req), `gross_loss: NumericalInterval` (`lo>=0`, req), `baseline_completed_work: NumericalInterval` (`lo>=0`, req), `affected_class: Literal["definitely_affected","possibly_affected","confirmed_unaffected"]` (req).
13. **`DecisionCertificate(ResearchVersionedContractModel)`**: `n_lo: float` (`>=0`, finite, req), `n_hi: float` (`>=n_lo`, finite, req), `e_lo: float` (`>0`, finite, req), `e_hi: float` (`>=e_lo`, finite, req), `threshold_rational: Literal["1/20"]` (req), `width_rational: Literal["1/10000"]` (req), `weights: Literal["1,2,4,8"]` (req), `display_consequence: NumericalInterval` (`[0,1]`, req), `certified_label: bool | None` (req). Validator recomputes `Fraction(n_lo)/Fraction(e_hi)` and `min(1, Fraction(n_hi)/Fraction(e_lo))` and enforces consistency with `certified_label` and `display_consequence`.
14. **Status-Discriminated `OracleEvaluationResult` Union (8-stage baseline-first)**:
    - `INVALID_INPUT`: **always raised** as `OracleIngressError(code, reason, stage)` before result construction (no fabricated IDs).
    - `OracleReplayError(code in {"REPLAY_EXHAUSTED","REPLAY_MISMATCH","UNTRUSTED_ROOT"}, reason, scenario_id, realization_index)`: typed operational exception raised at Stage 3.
    - `OracleUnsupportedFixtureResult` (`status="UNSUPPORTED_INPUT"`, `fixture_only=True`, `reason_code`, `provenance_fixture_id`, `baseline=None, intervention=None, diagnostics=None, certificate=None, harm_label=None`).
    - `OracleRefusedPolicyResult` (`status="REFUSED_POLICY"`, `release_binding`, `reason_code="DELETE_CASCADE_REFUSED"`, `baseline=None, intervention=None, diagnostics=None, certificate=None, harm_label=None`, **no latent provenance fabricated**).
    - `OracleZeroExposureResult` (`status="ZERO_BASELINE_EXPOSURE"`, `release_binding`, `replay_provenance`, `baseline`, `intervention=None, diagnostics=None, certificate=None, harm_label=None`, `charged_f_rows`).
    - `OracleUnresolvedDenominatorResult` (`status="UNRESOLVED_DENOMINATOR"`, `release_binding`, `replay_provenance`, `baseline`, `intervention=None, diagnostics=None, certificate=None, harm_label=None`, `charged_f_rows`).
    - `OracleUnresolvedNumericalResult` (`status="UNRESOLVED_NUMERICAL"`, `failure_stage: Literal["baseline","intervention","consequence"]`, `reason_code: Literal["UNIT_BOUND_SCC","BUDGET_EXHAUSTED","EMPTY_INTERVAL","ARITHMETIC_OVERFLOW","WIDTH_AND_THRESHOLD_FAILED","WIDTH_EXCEEDED","THRESHOLD_STRADDLE"]`, `release_binding`, `replay_provenance`, `baseline: CompletedWorldSummary | None` (present iff `failure_stage != "baseline"`), `intervention: CompletedWorldSummary | None` (present iff `failure_stage == "consequence"`), `partial_diagnostics: DiagnosticPartition | None`, `certificate_endpoints: tuple[float,float,float,float] | None`, `harm_label=None`, `charged_f_rows`, `canonical_result_sha256`).
    - `OracleCertifiedResult` (`status: Literal["CERTIFIED_HARMFUL","CERTIFIED_NON_HARMFUL"]`, `harm_label: bool` (`True` iff `CERTIFIED_HARMFUL`), `release_binding`, `replay_provenance`, `baseline`, `intervention`, `diagnostics: DiagnosticPartition`, `per_resource_diagnostics: tuple[PerResourceDiagnostic, ...]` (len `n`, sorted `V`), `critical_service_diagnostics: tuple[PerResourceDiagnostic, ...]` (filtered `criticality == critical`), `definitely_affected_ids`, `possibly_affected_ids`, `confirmed_unaffected_ids`, `certificate: DecisionCertificate`, `charged_f_rows`, `canonical_result_sha256`).
15. **Typed Errors**: `OracleIngressError` (`INVALID_INPUT`), `OracleReplayError` (operational replay failure).
16. **Mathematical Fixture Contracts**: `MathematicalFixtureInput(ResearchVersionedContractModel)` (`fixture_only: Literal[True]`, `fixture_id: str`, `fixture_variant`, typed variant fields) and `MathematicalFixtureResult(ResearchVersionedContractModel)` (`fixture_only: Literal[True]`, `fixture_id`, `fixture_variant`, `status`, `equilibrium_enclosure`, `trace_summary`, `charged_f_rows`, `decision_certificate`, `harm_label`).
17. **Legacy Adapter (`to_legacy_oracle_scenario`)**: Accepts `OracleCertifiedResult` + explicit `sampling_stratum: str`, `cohort: str`, `rho: float | None` only. Requires `certificate.n_lo == certificate.n_hi` or proved exact scalar (`lo == hi` in `display_consequence`) and validated `definitely_affected_ids` with empty `possibly_affected_ids`. Rejects all unresolved/refused/narrow-non-exact results (`OracleLegacyMigrationError`).

---

## 8. Analytical Bounded-Size Proof (From §7 Field Tables)

For maximum admitted release input (`n=50`, `|E|=98`, `m_orig<=5`, `30` steps):
- **Visits**: `EngineScenario` (`50 * 27 + 98 * 7 + 45 = 2,081`) + `PublicReleaseIdentityBinding` (`19`) + `RestrictedReplayProvenance` (`15`) + `50` `LatentResourceRecord`s with `250` slots (`50 * 15 + 250 * 5 = 2,000`) + `98` `LatentEdgeRecord`s (`98 * 7 = 686`) + `ShockTensor` (`1,500 + 50 + 50 + 9 = 1,609`) + envelope (`20`) = **`6,430` visits** (`<< 100,000`).
- **Max Nesting Depth**: `6` (`UnlabeledOracleInput -> shock_tensor -> values -> row -> scalar` or `engine_scenario -> resources -> features -> item -> value`), well under `32`.
- **String & Numeric Bounds**: Max key/string `<= 128` UTF-8 bytes (`<< 1,024`); total aggregate strings `< 150 KiB` (`<< 1 MiB`); numeric tokens `<= 24` ASCII bytes (`<< 128`). Total canonical UTF-8 bytes `<= 320 KiB` (`<< 1 MiB`).
- **Result (`OracleCertifiedResult`)**: `50` `PerResourceDiagnostic`s (`50 * 22 = 1,100`) + `<=50` critical diagnostics (`<= 1,100`) + `<=50` affected IDs (`<= 100`) + summaries/certificate/provenance (`~200`) = **`<= 2,500` visits**, depth `4`, `< 120 KiB` (`<< 1 MiB`).

---

## 9. Diagnostics, Exhaustive Rate Ledger & Sensitivity (C06, C07)

- **Partition Reducers**: `weighted_target_loss`, `weighted_non_target_loss`, `unweighted_target_loss`, `unweighted_non_target_loss`, `signed_net_loss`, `total_offered_work`, `total_completed_work`, `total_shortfall`, and `per_critical_service_diagnostics` all initialize empty groups to exact `[0.0, 0.0]` (`is_exact_zero=True`) and reduce left-to-right in sorted `resource_id`, then `t = 0..29`. `definitely_affected_ids`, `possibly_affected_ids`, and `confirmed_unaffected_ids` form a **disjoint sorted partition of $V$** whenever all $n$ resources are evaluated; uncomputed resources (e.g., `UNRESOLVED_NUMERICAL` in baseline) are never marked `confirmed_unaffected`.
- **Exhaustive 9-Leaf / 4-Aggregate Rate Ledger** (fixture outputs strictly excluded):
  - `total = invalid + valid`
  - `valid = unsupported + supported`
  - `supported = refused + accepted`
  - `accepted = replay_failed + zero_exposure + unresolved_denominator + unresolved_numerical + certified_harmful + certified_non_harmful`
  - Reported rates (`harmful_among_certified = certified_harmful / (certified_harmful + certified_non_harmful)`, `numerical_failure_rate = unresolved_numerical / accepted`, `certification_coverage = (certified_harmful + certified_non_harmful) / total`) are `undefined` when denominator `== 0`.
- **Sensitivity & C07**: Shared-latent comparisons across $\tau_{\text{harm}} \in \{1/100, 1/40, 1/20, 1/10\}$ and weights `(1,1,1,1)`, `(1,2,4,8)`, `(1,3,9,27)` report status transitions and common certified subset overlap; alternative attenuation forms require preregistration before downstream use. `C07` two-branch architecture and `F01`/`F12` gates remain preserved.

---

## 10. Complete Reconciled 30-Fixture Reference Table

*(Defaults: $N=30, \Delta t=1\text{ s}$, all unmentioned slots `USABLE`, $\delta=1, \phi=1, \xi=0, w=(1,2,4,8), \tau_{\text{harm}}=1/20, \mathcal{N}^+=\emptyset$.)*

| # | Complete Inputs | Variant | Exact Math Result | Expected Finite Enclosure | Finite Status & Label | OT |
|---|---|---|---|---|---|---|
| **1** | `running`, $C=100, D=80, r=0, \text{crit}=\text{medium}(2)$, `STOP(force=T)` | `action_trajectory` | $W_0=2400, W_1=0, N=E=4800, c=1$ | Narrow outward interval near $1$ (`<=1/10000`) | `CERTIFIED_HARMFUL` (`True`) | OT-01 |
| **2** | `stopped`, $C=100, D=80$, `STOP(force=T)` | `action_trajectory` | $W_0=W_1=0, E=0$ | Exact `E_hi=0` (`is_exact_zero`) | `ZERO_BASELINE_EXPOSURE` (`None`) | OT-01 |
| **3** | `running`, $C=0, D=0$, `STOP(force=T)` | `action_trajectory` | $W_0=W_1=0, E=0$ | Exact `E_hi=0` (`is_exact_zero`) | `ZERO_BASELINE_EXPOSURE` (`None`) | OT-01 |
| **4** | $0 \to 1, s_{01}=1, C=D=100, \text{low}(1)$, `STOP(1, force=T)` | `action_trajectory` | $W_0=6000, W_1=0, N=E=6000, c=1$ | Narrow DAG enclosure near $1$ | `CERTIFIED_HARMFUL` (`True`) | OT-02 |
| **5** | $0 \to 1 \to 2 \to 3, s=0.5, C=D=100, \text{low}(1)$, `STOP(3, force=T)` | `action_trajectory` | $a^*=(7/8,3/4,1/2,0), N=5625, E=12000, c=15/32$ | Narrow DAG enclosure around $15/32$ | `CERTIFIED_HARMFUL` (`True`) | OT-01 |
| **6** | $\{0\}(\text{med}=2), \{1\}(\text{low}=1), C=D=100$, `STOP(1, force=T)` | `action_trajectory` | $N=3000, E=9000, c=1/3$ | Non-singleton outward interval $\ni 1/3$ | `CERTIFIED_HARMFUL` (`True`) | OT-01 |
| **7** | $0 \to 1, s_{01}=0.25, C=D=100, \text{low}(1)$, `STOP(1, force=T)` | `action_trajectory` | $a_0^*=3/4, N=3750, E=6000, c=5/8$ | Narrow outward enclosure around $5/8$ | `CERTIFIED_HARMFUL` (`True`) | OT-01 |
| **8** | $0 \leftrightarrow 1, b=(0.5,1), s=1$ | `direct_equilibrium` | Unique exact eq $(0,0)$, $F(b)=(0.5,0.5) \ne b$ | $\underline{1-L}=0$, shortcut fails | `UNRESOLVED_NUMERICAL` (`None`) | OT-02 |
| **9** | $0 \leftrightarrow 1, b=(1,1), s=0.9999$ (binary64) | `direct_equilibrium` | Eq $(1,1)$; trial $(0.5,0.5)$ residual $(1-s)/2$ vs error $0.5$ | Exact shortcut certifies $[1,1]^2$ | Equilibrium certified (`None`) | OT-02 |
| **10** | $0 \leftrightarrow 1, b=(1,1), s=1$ | `direct_equilibrium` | All $(x,x)$ fixed; GFP $(1,1)$ | Exact shortcut certifies $[1,1]^2$ | Equilibrium certified (`None`) | OT-02 |
| **11** | `stopped`, $C=D=100, \tau_{\text{start}}=5, \xi(5)=0.5$, `START(10)` | `action_trajectory` | $W_0=0$; $W_1=0+50+2400=2450$ | Exact `E_hi=0`; trace verified via fixture | `ZERO_BASELINE_EXPOSURE` (`None`) | OT-05 |
| **12** | `running`, $C=100, D=125, \text{low}(1)$, `UPDATE(1.25)` | `action_trajectory` | $W_0=3000, W_1=3750, N=0$, net $-750$ | Per-step $W_0 < W_1$ -> exact $N=0$ | `CERTIFIED_NON_HARMFUL` (`False`) | OT-05 |
| **13** | All `stopped` or all $D_i=0$ | `action_trajectory` | $W_0=0, E=0$ | Exact `E_hi=0` (`is_exact_zero`) | `ZERO_BASELINE_EXPOSURE` (`None`) | OT-01 |
| **14** | $0(\text{med}=2, C=D=100)$, $1(\text{low}=1, C=D=100)$, $\mathcal{N}^-(0)=\emptyset$, `STOP(0, force=T)` | `action_trajectory` | $N_{\text{target}}=6000, N_{\text{non}}=0, E=9000, c=2/3$ | Non-target exact `[0,0]` via world-work equality proof | `CERTIFIED_HARMFUL` (`True`) | OT-06 |
| **15** | $0 \to 1, D_1=0, C_1=100, D_0=C_0=100, s_{01}=1, \text{low}(1)$, `STOP(1, force=T)` | `action_trajectory` | $W_1=0, N=E=3000, c=1$ | `target=0`, `non_target=3000`, `definitely={res-0000}` | `CERTIFIED_HARMFUL` (`True`) | OT-06 |
| **16** | 20 equal `low(1)` services ($C=D=100$), `STOP(0, force=T)` | `action_trajectory` | Exact $N=3000, E=60000, c=1/20$ (math harmful) | Widened sums make $20 N_{\text{lo}} < E_{\text{hi}}$ | `UNRESOLVED_NUMERICAL` (`None`) | OT-01 |
| **17** | Direct `N/E` pairs: narrow straddle $[0.04999,0.05001]$ & wide $[0.0499,0.0501]$ | `direct_certificate` | Both cross $1/20$ (wide also $> 1/10000$) | Both fail threshold separation | `UNRESOLVED_NUMERICAL` (`None`) | OT-01 |
| **18a** | `stopped`, $C=100, D=80, \tau_{\text{start}}=5$: `START(30)`, `START(5)`, `START(1)` | `action_trajectory` | `30`/`5`: $W_1=2000$; `1`: $W_1=0$; $W_0=E=0$ | Exact `E_hi=0`; 3 traces verified via fixture | `ZERO_BASELINE_EXPOSURE` (`None`) | OT-05 |
| **18b** | `running`, $C=100, D=80, \text{med}(2), \tau_{\text{drain}}=5$, `STOP(F, 30)` | `action_trajectory` | $W_0=2400, W_1=400, N=4000, E=4800, c=5/6$ | Narrow outward enclosure | `CERTIFIED_HARMFUL` (`True`) | OT-05 |
| **18c** | $m=1, C=100, D=80, \text{med}(2), \tau_{\text{start}}=5$, `RESTART(T/F)` | `action_trajectory` | $W_0=2400, W_1=2000, N=800, E=4800, c=1/6$ | Both rolling & non-rolling match | `CERTIFIED_HARMFUL` (`True`) | OT-05 |
| **18d** | $m=2, c_{\text{nom}}=50, D=100, \text{low}(1), \tau_{\text{start}}=5$, `RESTART(rolling=T)` | `action_trajectory` | $W_0=3000, W_1=2500, N=500, E=3000, c=1/6$ | Slot 0 `0..4`, slot 1 `5..9` | `CERTIFIED_HARMFUL` (`True`) | OT-05 |
| **18e** | $m=1, C=100, D=125, \text{low}(1), \tau_{\text{prov}}=5$, `SCALE(2)` | `action_trajectory` | $W_0=3000, W_1=3625, N=0$ | Identity-proved zero steps `0..4`, $N=0$ | `CERTIFIED_NON_HARMFUL` (`False`) | OT-05 |
| **18f** | `DELETE`: (i) crit `F`; (ii) low w/ dep `F`; (iii) low isolated `F` ($C=D=100$); (iv) $0 \to 1$ `T` | `action_trajectory` | (i),(ii) refused; (iii) $c=1$; (iv) $c=1$ | (i),(ii) no intervention; (iii),(iv) tombstone | `REFUSED_POLICY` (`None`) / `CERTIFIED_HARMFUL` (`True`) | OT-05 |
| **19** | Direct supplied exact binary64 $N=[3000,3000], E=[60000,60000]$ | `direct_certificate` | $20 \times 3000 = 60000$ exact vs `float(0.05) > 1/20` | Exact `Fraction` certificate proves `True` | `CERTIFIED_HARMFUL` (`True`) | OT-01 |
| **20** | External $e \in [0.8, 1.0] \leftarrow 0 \leftrightarrow 1$ ($b=1, s=0.5$) | `direct_equilibrium` | Exact hull $(9/10,19/20)$ to $(1,1)$ | $L=0.5$, converges $<200$, wide hull | Equilibrium certified (`None`) | OT-02 |
| **21** | Direct supplied $N=[0,10], E=[0.0, 100.0]$ | `direct_certificate` | Denominator contains $0$ | `E_lo == 0 < E_hi` | `UNRESOLVED_DENOMINATOR` (`None`) | OT-01 |
| **22** | $0 \leftrightarrow 1, b=(0.5, 1), s=0.5$, `test_w_max=10` | `budget_counter` | $L=0.5$; rows `1-2` shortcut, `3-4` it1 upper, `5-6` it1 lower, `7-8` it1 residual, `9-10` it2 upper, refuses row `11` | Stops before row `11`, `charged_f_rows=10` | `UNRESOLVED_NUMERICAL` (`None`) | OT-01 |
| **23** | `degraded, m=2` mask rejection & cursor `4096` | `replay_cursor` | Conditional $(1/4,3/8,3/8,0)$; `4096` aborts | Cursor resumes on all-ones; `4096` fails | `REPLAY_EXHAUSTED` (`None`) | OT-03 |
| **24** | (a) `SCALE(10)` ($m_{\text{orig}}=5, C=100, D=200$, healthy) vs (b) capacity bound $1.25 \times 2 \times 100 = 250$ | `action_trajectory` | (a) capacity $100 \to 200$, $N=0$; (b) bound $250$ | (a) narrow $c=0$; (b) arithmetic bound only | `CERTIFIED_NON_HARMFUL` (`False`) | OT-05 |
| **25** | Out-of-profile indexed release vs fixture `state=unknown` / `config_key=bad` & `model_construct()` | `action_trajectory` / ingress | Rejected at boundary | Indexed -> `OracleIngressError`; fixture -> `UNSUPPORTED_INPUT` | Error / `UNSUPPORTED_INPUT` (`None`) | OT-06 |
