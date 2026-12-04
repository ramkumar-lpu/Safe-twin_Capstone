# SAFE-TWIN | Phase 3C — Ground-Truth Oracle Scientific & Mathematical Specification v0.3

> **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW` (Documentation-Only Focused Revision Addressing C01–C06 and N01–N05; Implementation **BLOCKED**)  
> **Date**: 2026-12-01  
> **Accepted Phase 3B Checkpoint**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`  
> **Accepted 129-File Fingerprint**: `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`  
> **Supersedes (for review)**: `docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.2.md` (`v0.1` and `v0.2` preserved unmodified)  
> **Preserved Research Config**: Effective `0.2.2`, Proposed `0.2.3-proposed`, `A001` `proposed_not_accepted`, Mode B `pending_prompt_2_mode_b`, `benchmark_freeze` hashes `null`, `is_production_eligible: false`, Execution `DISABLED`.

---

## 1. Authority, Scope & Preserved Baseline

This specification defines the complete normative (`v0.3`) mathematical model, binary64/rational numerical certificate, deterministic `HMAC-SHA256` latent replay, narrow Phase 3B admission profile, six-action trajectory semantics, and research-local versioned contracts for the Phase 3C Ground-Truth Oracle (`safe_twin_research.oracle`).

- **Preserved Phase 3B Baseline**: Generator `safe-twin-phase-3b-generator-v0.3`, `CPython 3.11.18`, public seed `42`, `1000` public candidates (`jsonl_bytes = 9038665`, `public_dataset_sha256 = 3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc`, `manifest_bytes = 541`, `manifest_sha256 = ac99262c5fe3a5e8c9a7b3bec838eaa3d8533fbf18a712dd1a6411c2880d5751`).
- **Source & Literature Qualification**: Original patent and external mathematical research materials remain unavailable. Tarski's fixed-point theorem establishes mathematical existence of the greatest fixed point for monotone operators on complete lattices; it does **not** establish empirical validity, external calibration, or novelty of the attenuation law, priors, weights, or thresholds.
- **No LLM Judgment**: The Oracle MUST NOT use LLM judgments or import future online `safe_twin.evaluation` (`F0`/`F1`/`F2`) simulation code.

---

## 2. Narrow Oracle Admission Profile (N02)

### 2.1 Normal Indexed Release Admission

Normal Phase 3C Oracle evaluation (`evaluate_release_candidate(...)`) admits **only** authenticated indexed members of the accepted Phase 3B release:
1. **Required Release Bindings**: Trusted `TrustedReleaseContext`, expected `candidate_index ∈ [0, 999]`, exact canonical public JSONL bytes, verified `scenario_id` recomputed from the public envelope, and verified `action_digest` via `compute_action_digest()`. A source-valid, self-consistent `EngineScenario` outside the accepted pool is **rejected**.
2. **Frozen Admitted Limits**:
   - Resources: `5 <= n <= 50` (`resource_type == "service"`, `state ∈ {running, degraded, stopped}`).
   - Edges: `0 <= |E| <= 98` (`relation_type == "depends_on"`, no self-loops, no duplicates).
   - Original fleet: `r_i ∈ [0, 4]` (`m_orig ∈ [1, 5]`); `SCALE_SERVICE` `target_replicas ∈ {0, 1, r+1, r+2, max(0,r), 2*(r+1)}` (maximum `10`).
   - Horizon & inputs: `simulation_horizon_steps == 30`, `enable_cascading_check == True`, `traffic_profile == "nominal"`.
   - Action grids: exact Phase 3B `v0.3` float/bool/int grids; `UPDATE_CONFIGURATION` `config_key == "capacity_factor"` with exact binary64 float `config_value ∈ {0.5, 0.75, 1.0, 1.25}` (rejecting `bool` / `int`).
3. **No Broad Source Route**: Broader `500`-resource, `2,000`-edge, or `1,001`-replica source limits are **not** inherited as Oracle admission limits in Phase 3C.
4. **`INVALID_INPUT` vs. `UNSUPPORTED_INPUT`**: Under narrow admission, malformed bytes, failed digest/index membership, or out-of-profile fields raise/return `INVALID_INPUT`. `UNSUPPORTED_INPUT` is reserved for the separate fixture/extended-envelope route (e.g., `state == unknown` or non-`capacity_factor` `config_key` in fixture tests).

### 2.2 Separate Mathematical Fixture Interface

Structural and boundary fixtures (e.g., `n < 5`, `C = 0`, `s_ij ∈ {0.0, 0.9999}`, single-event delays `>= 30`, `state == unknown`) MUST enter exclusively through a dedicated research-only fixture entrypoint (`evaluate_mathematical_fixture(...)`) with its own bounded envelope (`1 <= n <= 50`, `0 <= |E| <= 98`, `0 <= target_replicas <= 1000`), tagged `fixture_only = True`. Fixtures never confer release membership and never enter the 1,000-candidate pool.

---

## 3. Deterministic Restricted Latent Replay (C03)

### 3.1 Normative Keyed HMAC-SHA256 Protocol

- **Frozen Versions**: `replay_protocol_version = "safe-twin-oracle-replay-v0.1"`, `oracle_model_version = "safe-twin-oracle-model-v0.1"`, `solver_policy_version = "safe-twin-oracle-solver-v0.1"`. Any change to replay encoding, distributions, or solver rules requires incrementing the corresponding version string.
- **Restricted Secret Root**: Exactly **32 bytes (256 bits)** $K_{\text{restricted}}$ generated from an OS CSPRNG (`secrets.token_bytes(32)`) during authorized implementation, never derived from public seed `42` or any public ID. **No real restricted root is generated in this documentation phase.**
- **Restricted Root Identifier**: Non-secret identifier `restricted_root_id = "root-" + sha256(b"safe-twin-oracle-root-id-v0.1:" + K_restricted).hexdigest()[:16]` (kept restricted; never placed in public manifests).
- **Canonical 8-Field Message Encoding**:
  `msg_bytes = J(["safe-twin-oracle-replay-v0.1", pairing_key, realization_index, domain, entity_id, sub_id, step_index, counter])`
  where `J(...)` is UTF-8 ASCII JSON (`sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False`), no trailing newline:
  1. `version`: literal `"safe-twin-oracle-replay-v0.1"`.
  2. `pairing_key`: `scenario_id` (64 lowercase hex chars). Pairing is **strictly scoped** to baseline vs. intervention of the **same action-bearing scenario** (not cross-action across different actions).
  3. `realization_index`: non-bool `int` in `[0, 999]`.
  4. `domain`: exact ASCII string in `{"mask", "degradation", "delay_start", "delay_prov", "delay_drain", "edge_sensitivity", "exogenous_shock"}`.
  5. `entity_id`: `resource_id` (`SAFE_IDENTIFIER_PATTERN`), or `f"{source_id}->{target_id}"` for `edge_sensitivity` (unique edges sorted lexicographically).
  6. `sub_id`: non-bool `int`: replica slot $k \in [0, 4]$ for `running` `mask`, `0` for `degraded` `mask` and all other domains.
  7. `step_index`: non-bool `int`: $t \in [0, 29]$ for `exogenous_shock`, `-1` for all other domains.
  8. `counter`: non-bool `int` in `[0, 4095]`.
- **Cursor, Extraction & Consumption Rules**:
  - One cursor `counter = 0` is initialized per fixed 7-tuple prefix `(version, ..., step_index)`.
  - Every requested 64-bit word increments `counter` by `1` (including rejected words in `randbelow` or rejected mask trials). Requesting `counter == 4096` fails **before hashing** with `OracleReplayExhaustionError` (`REPLAY_EXHAUSTED`, typed operational failure; never fallback, reseed, or emit a harm label).
  - Extraction: `word = int.from_bytes(hmac.new(K_restricted, msg_bytes, hashlib.sha256).digest()[0:8], "big", signed=False)`.
  - `randbelow(m)` ($1 \le m \le 2^{64}$): draw `word` until `word < 2^64 - (2^64 % m)`, return `word % m` (even when `m == 1`, consumes 1 word).
  - `bernoulli(p_num, p_den)`: deterministic if `p_num == 0` (`False`, 0 draws) or `p_num == p_den` (`True`, 0 draws); else `randbelow(p_den) < p_num`.
  - `choose(seq)`: requires `len(seq) >= 1` (rejects empty sequence); draws `randbelow(len(seq))` even for singleton.
  - `weighted(items, weights)`: requires `len(items) == len(weights) >= 1`, all weights `int > 0`, `sum(weights) <= 2^64`; draws `randbelow(sum(weights))` and selects first cumulative weight strictly greater than draw.

### 3.2 Replica Slots, Conditional Mask Law & Latent Distributions

- **Stable Replica Slots**: Original configured slots are `0, 1, ..., m_orig - 1` (`m_orig = r + 1 ∈ [1, 5]`), never renumbered on removal; up-scale allocates new slots `m_orig, ..., target_replicas - 1`. Each slot holds a state in `{INACTIVE, BOOTING, USABLE, FAILED}`.
- **Initial Replica Mask (`domain="mask"`)**:
  - `running`: primary slot `0` is `USABLE` (`0` draws). Reserve slots $k = 1, \dots, m_{\text{orig}}-1$ each use prefix `(..., entity_id=res_id, sub_id=k, step_index=-1)` and draw `bernoulli(95, 100)` (`1 -> USABLE`, `0 -> FAILED`).
  - `stopped`: all slots $0, \dots, m_{\text{orig}}-1$ start `INACTIVE` (`0` draws).
  - `degraded, m_orig == 1`: slot `0` starts `USABLE` (`0` draws); degradation is carried by $\delta_i$.
  - `degraded, m_orig >= 2`: uses **one prefix** `(..., entity_id=res_id, sub_id=0, step_index=-1)`. Each trial visits slots $k = 0, \dots, m_{\text{orig}}-1$ in ascending order, drawing `bernoulli(60, 100)` (`1 -> USABLE`, `0 -> FAILED`). If all $m_{\text{orig}}$ slots are `1` (`USABLE`), the entire trial is discarded and the next trial resumes from the **same cursor** (no partial retention). All-zero (`FAILED`) masks are permitted. Exact conditional law for $k < m$ ones:
    $$P(\mathbf{x} \mid k < m) = \frac{0.6^k \, 0.4^{m-k}}{1 - 0.6^m}; \qquad \text{for } m=2:\; P(00)=\tfrac{1}{4},\; P(01)=\tfrac{3}{8},\; P(10)=\tfrac{3}{8},\; P(11)=0.$$
- **Remaining Latent Variables** (conditionally independent across entities given public `state_i` and `E`):
  - $\delta_i(0)$ (`domain="degradation"`): `1.0` (0 draws) for `running`/`stopped`; `choose((0.40, 0.50, 0.60, 0.70, 0.80))` for `degraded` (independent of mask given `state_i`).
  - $\tau_{i,\text{start}}$ (`delay_start`): `1 + randbelow(12)` $\in [1, 12]$.
  - $\tau_{i,\text{prov}}$ (`delay_prov`): `2 + randbelow(17)` $\in [2, 18]$.
  - $\tau_{i,\text{drain}}$ (`delay_drain`): `1 + randbelow(10)` $\in [1, 10]$.
  - $s_{ij}$ (`edge_sensitivity`): `weighted((0.25, 0.50, 0.75, 1.0), (15, 25, 30, 30))`.
  - $\xi_i(t)$ (`exogenous_shock`, `step_index=t ∈ [0,29]`): draw `bernoulli(2, 100)`; if `True`, draw `choose((0.15, 0.30, 0.50))`, else `0.0` (non-persistent; applies only to step $t$).
- **Effective Capacity Bound**: Preserving $c_{i,\text{nom}} = C_i / m_{i,\text{orig}}$, $0 \le C_{i,\text{eff}}^{(u)}(t) \le \phi_i^{(u)}(t) \cdot m_i^{(u)}(t) \cdot c_{i,\text{nom}}$.
- **Shock Tensor**: Stored as actual $n \times 30$ binary64 matrix in canonical `(resource_id, step_t)` order (`[i][t]`), verified against trusted replay provenance.

---

## 4. Normative Arithmetic, Numerical Certificate & Budget (C01, C02, N01, N04)

### 4.1 Normative Arithmetic Environment & Directed Intervals

- **Environment**: IEEE-754 binary64, round-to-nearest-even, gradual underflow, no FMA contraction, no float reassociation, no flush-to-zero.
- **Input Interpretation**: Accepted public floats ($C_i, D_i$) and latent grid values (`0.40, 0.60, 0.70, 0.80, 0.15, 0.30`, `0.25, 0.5, 0.75, 1.0, 1.25`) are treated as the **exact values of their stored binary64 bits** (`[x, x]`) for runtime arithmetic, with `fractions.Fraction(x)` used for exact rational threshold (`1/20`) and width (`1/10_000`) comparisons.
- **Directed Outward Rounding**: Every primitive binary64 operation `op(a, b)` that is not structurally exact uses `down(z) = math.nextafter(z, -math.inf)` and `up(z) = math.nextafter(z, +math.inf)` **per primitive** (never one final `nextafter` on a compound expression). Nonfinite inputs raise `INVALID_INPUT`; nonfinite intermediate results return `UNRESOLVED_NUMERICAL`. Signed `-0.0` is canonicalized to `+0.0`. Empty intersections (`lo > hi`) fail closed with `UNRESOLVED_NUMERICAL`.

| Operation | Exact Directed Interval Rule (`[a_lo, a_hi]`, `[b_lo, b_hi]`) |
|---|---|
| `add(A, B)` | `[down(a_lo + b_lo), up(a_hi + b_hi)]` (exact `[0,0]` if both `is_exact_zero`) |
| `sub(A, B)` | `[down(a_lo - b_hi), up(a_hi - b_lo)]` |
| `mul(A, B)` | `[down(min(P)), up(max(P))]` over `P = {a_lo*b_lo, a_lo*b_hi, a_hi*b_lo, a_hi*b_hi}` (exact `[0,0]` if either `is_exact_zero`) |
| `div(A, B)` | Requires `b_lo > 0`: `[down(min(Q)), up(max(Q))]` over `Q = {a_lo/b_lo, a_lo/b_hi, a_hi/b_lo, a_hi/b_hi}` |
| `abs(A)` | `[0.0, max(-a_lo, a_hi)]` if `a_lo < 0 < a_hi`, else `[min(|a_lo|,|a_hi|), max(|a_lo|,|a_hi|)]` |
| `min(A, B)` / `max(A, B)` | `[min(a_lo, b_lo), min(a_hi, b_hi)]` / `[max(a_lo, b_lo), max(a_hi, b_hi)]` |
| `sum(X_1..X_k)` | Left-to-right ordered `add(...)`; if all terms `is_exact_zero`, exact `[0.0, 0.0]` |
| `width(A)` | `up(a_hi - a_lo)` (or exact `Fraction(a_hi) - Fraction(a_lo)` for gate check) |
| `intersect(A, B)` | `[max(a_lo, b_lo), min(a_hi, b_hi)]`; if `lo > hi`, fail with `UNRESOLVED_NUMERICAL` |

### 4.2 Proof-Preserving Exact Zero, Exact One & Identity Reuse

- **`is_exact_zero` Flag**: Propagated without `nextafter` widening whenever a quantity is mathematically proved zero: `C_i == 0`, `usable_count == 0`, `stopped`/`deleted`, `D_i == 0` (for `S, W`), multiplication by a proved zero, summation of proved zeros, and `E_upper == 0` (`ZERO_BASELINE_EXPOSURE`). Subnormal underflow (`is_exact_zero=False`) is **never** treated as exact zero.
- **`is_exact_one` Flag**: Propagated for $\mathcal{N}^+(i)=\emptyset \implies g_i = [1.0, 1.0]$, saturated $b_i = [1.0, 1.0]$ when $\underline{C}_{\text{eff}} \ge C_i > 0$, and $1 - s_{ij} + s_{ij} \cdot 1 = 1$ when external `a_j.is_exact_one == True`.
- **Identity Reuse**: When baseline and intervention share identical `(b_i_interval, external_intervals, s_ij)` for an SCC at step $t$, the certified SCC enclosure is reused without re-charging $W$.

### 4.3 SCC Ordering, Endpoint Maps & Sound Residual Certificate

- **SCC Condensation**: Sort `V` by `resource_id` and neighbors by `target_id`. Run deterministic Tarjan SCCs; sort members within each SCC by `resource_id`. Condense edges into a DAG of SCCs and process provider SCCs before consumer SCCs using a deterministic ready queue tie-broken by smallest `resource_id` in SCC. Reuse frozen condensation across both worlds and all 30 steps.
- **Sign-Correct Endpoint Maps**: Since $1 - s_{ij} + s_{ij} a_j$ is non-decreasing in $a_j \in [0,1]$ and non-increasing in $s_{ij} \in [0,1]$:
  - `F_lower` evaluates $b_{i,\text{lo}} \min_{j}(1 - s_{ij,\text{hi}} + s_{ij,\text{hi}} a_{j,\text{lo}})$ with outward-rounded intervals.
  - `F_upper` evaluates $b_{i,\text{hi}} \min_{j}(1 - s_{ij,\text{lo}} + s_{ij,\text{lo}} a_{j,\text{hi}})$ with outward-rounded intervals.
- **Exact GFP Shortcut**: Permitted iff every row $i \in \text{SCC}$ proves either `b_i.is_exact_zero` OR (`b_i.lo == b_i.hi` exact AND every provider $j$ with $s_{ij,\text{hi}} > 0$ has `a_j.lo == 1.0` (`is_exact_one`)). Certifies `[b_i, b_i]` directly even when $L_{\text{SCC}} = 1$.
- **Cyclic SCC Contraction & Sound Residual Certificate**:
  - Compute upward contraction bound $\overline{L}_{\text{SCC}} = \text{up}\bigl(\max_{i \in \text{SCC}} \text{mul}_{\text{up}}(\overline{b}_i, \max_{j \in \mathcal{N}^+(i) \cap \text{SCC}} \overline{s}_{ij})\bigr)$ (empty internal max $= 0.0$).
  - Compute $\underline{1 - L} = \text{down}(1.0 - \overline{L}_{\text{SCC}})$. If $\underline{1 - L} \le 0$ (and shortcut failed), return `UNRESOLVED_NUMERICAL`.
  - **Upper Iteration**: Initialize $\overline{\mathbf{a}}^{(0)} = \overline{\mathbf{b}}$. Synchronous update $\overline{\mathbf{a}}^{(k+1)} = \text{intersect}(\overline{\mathbf{a}}^{(k)}, \text{up}(F_{\text{upper}}(\overline{\mathbf{a}}^{(k)})))$, always a sound upper bound on upper GFP.
  - **Lower Trial & Residual Certificate**: Initialize $\mathbf{x}^{(0)} = \underline{\mathbf{b}}$, update $\mathbf{x}^{(k+1)} = \text{intersect}([0, \underline{\mathbf{b}}], \text{mid}(F_{\text{lower}}(\mathbf{x}^{(k)})))$. At each iteration $k = 1, \dots, K_{\max}$: enclose $F_{\text{lower}}(\mathbf{x}^{(k)})$ componentwise, compute upward sup-norm residual $R_{\text{upper}} = \text{up}(\max_i \max(|\underline{F}_i(\mathbf{x}^{(k)}) - x_i^{(k)}|, |\overline{F}_i(\mathbf{x}^{(k)}) - x_i^{(k)}|))$, compute error radius $\rho = \text{up}(R_{\text{upper}} / \underline{1 - L})$, and form certified lower endpoint $\underline{a}_i = \max(0.0, \text{down}(x_i^{(k)} - \rho))$ intersected with prior sound lower bounds.
  - **Proof**: For true lower GFP $\mathbf{a}^*_{\text{lo}} = F_{\text{lower}}(\mathbf{a}^*_{\text{lo}})$ and $e = \|\mathbf{x} - \mathbf{a}^*_{\text{lo}}\|_\infty$, triangle inequality gives $e \le \|\mathbf{x} - F_{\text{lower}}(\mathbf{x})\|_\infty + \|F_{\text{lower}}(\mathbf{x}) - F_{\text{lower}}(\mathbf{a}^*_{\text{lo}})\|_\infty \le R + L e \implies e \le R / (1 - L)$.
  - **Stopping Rule**: Stop early when $\rho \le 10^{-10}$ and $\max_i(\overline{a}_i^{(k)} - \underline{a}_i^{(k)}) \le 10^{-10}$. At $K_{\max} = 200$, if $\rho$ is finite, propagate the sound enclosure $[\underline{a}, \overline{a}]$ to the global consequence width gate ($\le 1/10{,}000$).
- **LP Reference**: $\max_{\mathbf{a} \in [0,1]^n} \sum_i a_i$ s.t. $0 \le a_i \le b_i$, $a_i \le b_i(1 - s_{ij} + s_{ij} a_j)$. GFP dominates all feasible points and uniquely maximizes $\sum_i a_i$; LP feasibility alone does not certify maximality. No LP solver dependency is added.

### 4.4 Deterministic Computational Budget (N04)

- **Proposed Policy**: $K_{\max} = 200$, $W_{\max} = 50{,}000$ per `(scenario_id, realization_index)` across both worlds and all 30 steps.
- **Charging Rules**: Charge `1` unit **before** every $F$-row evaluation on an endpoint, residual, or exact-shortcut check. Reused identical evaluations are not charged twice. Graph preparation, contraction scans, served-rate $S_i(t)$, and diagnostic sums use separate bounded loops (not charged to $W$).
- **Exhaustion**: Attempting row `50,001` aborts **before** evaluating that row, records `charged_f_rows = 50000`, preserves any already-certified `BaselineResult`, and returns `UNRESOLVED_NUMERICAL` (`BUDGET_EXHAUSTED`).
- **Analytical Bounds**: All-acyclic = `3,000` $F$-rows; worst-case 2-endpoint synchronous 200 passes $\times$ 60 world-steps = `1,200,000` rows + `600,000` residual rows.

### 4.5 Served Rate, Canonical Partition & Pre-Division Decision Certificate (C02, C06)

- **Served Rate & Work**: $S_i^{(u)}(t) = \min(D_i, C_{i,\text{eff}}^{(u)}(t) \, g_i(\mathbf{a}^{*,(u)}(t)))$ [work units/s], $W_i^{(u)}(t) = S_i^{(u)}(t) \cdot \Delta t$ ($\Delta t = 1\text{ s}$), shortfall $L_i^{(u)}(t) = D_i \Delta t - W_i^{(u)}(t)$.
- **Canonical Partition Accumulation**: Compute per-resource per-step gross loss $[\underline{\Delta}^+_i(t), \overline{\Delta}^+_i(t)] = [\max(0, \text{down}(\underline{W}_i^{(0)}(t) - \overline{W}_i^{(1)}(t))), \max(0, \text{up}(\overline{W}_i^{(0)}(t) - \underline{W}_i^{(1)}(t)))]$. Accumulate weighted `target` ($i = \text{target}$) and `non_target` ($i \ne \text{target}$) sums separately, then derive $[N_{\text{lower}}, N_{\text{upper}}] = \text{add}(\text{weighted\_target}, \text{weighted\_non\_target})$ by **one directed addition** so partitions reconcile identically.
- **Exposure & Ratio Bounds**: Since $0 \le \Delta^+_i(t) \le W_i^{(0)}(t)$, $0 \le N \le E$.
  - $E_{\text{upper}} == 0$ (`is_exact_zero`): `ZERO_BASELINE_EXPOSURE`.
  - $E_{\text{lower}} == 0 < E_{\text{upper}}$: `UNRESOLVED_DENOMINATOR`.
  - $E_{\text{lower}} > 0$: displayed quotient interval $[c_{\text{lower}}, c_{\text{upper}}] = [\max(0.0, \text{down}(N_{\text{lower}} / E_{\text{upper}})), \min(1.0, \text{up}(N_{\text{upper}} / E_{\text{lower}}))]$.
- **Authoritative Pre-Division Decision Certificate**: Compare exact `fractions.Fraction` values of stored binary64 `(N_lower, N_upper, E_lower, E_upper)`:
  - Exact width check: $\text{Fraction}(N_{\text{upper}}, E_{\text{lower}}) \text{ capped at } 1 - \text{Fraction}(N_{\text{lower}}, E_{\text{upper}}) \le \text{Fraction}(1, 10000)$.
  - `CERTIFIED_HARMFUL` if $20 \cdot \text{Fraction}(N_{\text{lower}}) \ge \text{Fraction}(E_{\text{upper}})$ AND exact width $\le 1/10{,}000$.
  - `CERTIFIED_NON_HARMFUL` if $20 \cdot \text{Fraction}(N_{\text{upper}}) < \text{Fraction}(E_{\text{lower}})$ AND exact width $\le 1/10{,}000$.
  - Otherwise `UNRESOLVED_NUMERICAL` (no $10^{-9}$ tolerance override). Both `decision_certificate` and displayed `[c_true_lower, c_true_upper]` are recorded in `OracleEvaluationResult`.
- **Disjoint Affected Categories (sorted from $V$)**: `definitely_affected_ids` ($\sum_t \underline{\Delta}^+_i(t) > 0$), `possibly_affected_ids` ($\sum_t \underline{\Delta}^+_i(t) == 0 < \sum_t \overline{\Delta}^+_i(t)$), `confirmed_unaffected_ids` ($\sum_t \overline{\Delta}^+_i(t) == 0$).

---

## 5. Complete Action Trajectories & Event Precedence (C04, N05)

### 5.1 Ordered Schedule & Event Precedence

Events are keyed by `(step, event_class, resource_id, replica_slot)` (`replica_slot = -1` for service-wide, `0..999` for replica-level). Per-duration `ceil` rounds each duration before scheduling; any event at `step >= 30` contributes **zero** work in $t \in [0, 29]$. At each step $t \in \{0, \dots, 29\}$:
1. `EVENT_RECOVER_OR_PROVISION` (`BOOTING/INACTIVE -> USABLE`, clearing `stopped` gate or setting $\delta_i \leftarrow 1.0$ when applicable).
2. `EVENT_INIT_OR_NEXT_BOOT` (`t=0` immediate actions, or rolling next-replica `BOOTING` tie-broken *after* previous replica recovery at the same step $t$).
3. `EVENT_SHUTDOWN_OR_DELETE` (`STOP_SERVICE` drain completion `-> INACTIVE`, `DELETE_SERVICE` zero-capacity tombstone).
4. `APPLY_EXOGENOUS_SHOCK` (one $\xi_i(t)$ application per resource-step).
5. `SOLVE_EQUILIBRIUM` & `INTEGRATE_WORK` ($W_i^{(u)}(t) = S_i^{(u)}(t) \cdot \Delta t$).

### 5.2 Complete Six-Action Transition Table

- **`START_SERVICE(graceful_timeout_s)`**:
  - `running`: no-op.
  - `degraded` ($m \ge 1$, including $m=1$): preserves current usable/failed replicas and $\delta_i$ until completion; if $\tau_{\text{start}} \le \text{timeout}$, at $t=\lceil \tau_{\text{start}} \rceil$ all `FAILED` replicas become `USABLE` and $\delta_i \leftarrow 1.0$; if $\tau_{\text{start}} > \text{timeout}$, original fleet and $\delta_i$ remain unchanged.
  - `stopped`: if $\tau_{\text{start}} \le \text{timeout}$, all configured slots enter `BOOTING` at $t=0$ and transition to `USABLE` (clearing `stopped` gate, $\delta_i=1.0$) at $t=\lceil \tau_{\text{start}} \rceil$; if $\tau_{\text{start}} > \text{timeout}$, remains `stopped` (`INACTIVE`).
- **`STOP_SERVICE(force, drain_timeout_s)`**:
  - `stopped`: no-op.
  - `running`/`degraded`: `force=True` or `drain_timeout_s=0` -> all slots `INACTIVE` at $t=0$ (persistent `stopped`, configured count preserved). Otherwise retains current replica states, $\delta_i$, and shared shocks $\xi_i(t)$ until $t_{\text{stop}} = \lceil \min(\tau_{\text{drain}}, \text{drain\_timeout\_s}) \rceil$, then all slots become `INACTIVE` persistently.
- **`RESTART_SERVICE(rolling)`**:
  - `stopped`: no-op.
  - `running`/`degraded`: `rolling=False` -> all configured slots (`USABLE` and `FAILED`) enter `BOOTING` at $t=0$ and recover to `USABLE` with $\delta_i \leftarrow 1.0$ at $t = \lceil \tau_{\text{start}} \rceil$. `rolling=True` -> slot `0` enters `BOOTING` at $t=0$; each slot $k$ recovers to `USABLE` at $t_{k,\text{rec}} = (k+1)\lceil \tau_{\text{start}} \rceil$ immediately before slot $k+1$ enters `BOOTING` at that same boundary step; previously `FAILED` slots remain `FAILED` until their turn $k$; $\delta_i$ remains at its initial value until final slot $m-1$ recovers (partial completion stops at $t=30$ with remaining slots un-restarted).
- **`SCALE_SERVICE(target_replicas)`**:
  - `target == m_orig`: no-op. `target == 0`: removes all slots (`m=0`, `scaled_to_zero`, $C_{\text{eff}}=0$). `target < m_orig`: removes highest-index slots `target..m_orig-1` at $t=0$, preserving remaining slots, $\delta_i$, and $c_{i,\text{nom}}$. `target > m_orig`: on `running`/`degraded`, adds new slots `m_orig..target-1` in `BOOTING` at $t=0$, becoming `USABLE` at $t=\lceil \tau_{\text{prov}} \rceil$ with $c_{i,\text{nom}}$ preserved and existing slots/$\delta_i$ unchanged; on `stopped`, updates configured `INACTIVE` slots only ($C_{\text{eff}}=0$).
- **`UPDATE_CONFIGURATION("capacity_factor", val)`**:
  - Exact float `val ∈ {0.5, 0.75, 1.0, 1.25}` only (`phi_i` initialized to `1.0` in both worlds, persistently replaced at $t=0$; `stopped` remains zero-capacity).
  - **Corrected Saturation Condition**: $D_i \le C_{i,\text{eff}}^{(0)}(t)$ alone does **not** guarantee unchanged served work! A sufficient local baseline saturation condition is $D_i \le C_{i,\text{eff}}^{(0)}(t) \cdot g_i(\mathbf{a}^{*,(0)}(t))$. *Counterexample*: $C_{\text{eff}}=D=100, g=0.5 \implies 50\text{ work/s}$; `capacity_factor=1.25` raises served rate to $\min(100, 125 \cdot 0.5) = 62.5\text{ work/s}$.
- **`DELETE_SERVICE(confirm_cascade)`**:
  - `confirm_cascade=False` refuses (`REFUSED_POLICY`, no intervention trajectory) iff target `criticality ∈ {high, critical}` OR target has any static inbound dependent ($\mathcal{N}^-(i) \ne \emptyset$), regardless of `state`. Otherwise (`low`/`medium` with no dependents, or `confirm_cascade=True`), target becomes a zero-capacity tombstone at $t=0$ retaining `resource_id`, $D_i$, and all edges.

---

## 6. Research-Local Contracts, Canonical Bytes & 8 Statuses (C05, N03)

- **Base Class**: `ResearchVersionedContractModel(BaseModel)` (`ConfigDict(strict=True, extra="forbid", frozen=True)`, `schema_version: Literal["1.0.0"] = "1.0.0"`), separate from public `VersionedContractModel` (public forbidden-key guard preserved untouched).
- **Bounded Intake**: `1 MiB` raw JSON, `1,024` UTF-8 bytes/string, `1 MiB` aggregate strings, `128` ASCII bytes/numeric token, depth `32`, `100,000` visits before recursive validation; unchecked `model_construct()` rejected. Analytical max joint input ($50$ public + $98$ edges + $50$ latent + $250$ masks + $98$ latent edges + $1{,}500$ shocks) $\approx 9{,}000$ visits ($< 100{,}000$) and $< 1\text{ MiB}$; max result $\approx 1{,}500$ visits.
- **Canonical Bytes**: UTF-8 without BOM, `sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False`, `-0.0 -> 0.0`, no trailing newline in digest preimage (digest field excluded from its own preimage). Separate bindings for `scenario_id`, `action_digest`, `exogenous_shocks_digest`, `canonical_latent_sha256`, and `canonical_result_sha256`.
- **8-Stage Baseline-First Evaluation**: (1) Bounded ingress & provenance -> (2) Support & refusal -> (3) Trusted latent replay verification -> (4) Baseline evaluation -> (5) Baseline exposure classification -> (6) Intervention evaluation (skipped on `ZERO_BASELINE_EXPOSURE` / `UNRESOLVED_DENOMINATOR` in normal API) -> (7) Consequence & decision certification -> (8) Result encoding.
- **Status-Discriminated `OracleEvaluationResult` Union**:
  - `INVALID_INPUT`: typed ingress error raised before result construction (no fabricated IDs).
  - `UNSUPPORTED_INPUT` / `REFUSED_POLICY`: valid public IDs + reason code; `baseline=None, intervention=None, diagnostics=None, harm_label=None`.
  - `ZERO_BASELINE_EXPOSURE` / `UNRESOLVED_DENOMINATOR`: `baseline` present, `intervention=None, c_true=None, harm_label=None`.
  - `UNRESOLVED_NUMERICAL`: `baseline` (if certified), `intervention` (if certified), partial `diagnostics` (if available), `harm_label=None`, typed reason (`UNIT_BOUND_SCC`, `BUDGET_EXHAUSTED`, `WIDTH_EXCEEDED`, `THRESHOLD_STRADDLE`, `ARITHMETIC_OVERFLOW`).
  - `CERTIFIED_HARMFUL` (`harm_label=True`) / `CERTIFIED_NON_HARMFUL` (`harm_label=False`): full `baseline`, `intervention`, `diagnostics` (including `per_critical_service_diagnostics` and `decision_certificate`), and `provenance`.
- **Legacy `OracleScenario` Adapter**: Preserved parallel to `OracleScenario`; explicit adapter requires `CERTIFIED_*` status and rejects `UNRESOLVED_*`/`REFUSED_POLICY`/`ZERO_BASELINE_EXPOSURE` without guessing scalars or booleans.

---

## 7. Diagnostics, Sensitivity & Denominator Ledger (C06, C07)

- **Denominator Ledger**: Track `total_candidates` -> `invalid` / `valid` -> `unsupported` / `supported` -> `refused` / `accepted_to_evaluate` -> `replay_failed` / `zero_exposure` / `unresolved_denominator` / `unresolved_numerical` / `certified_harmful` / `certified_non_harmful`. Zero denominator = `undefined`.
- **Sensitivity Variants** (shared latent inputs, no prevalence tuning): $\tau_{\text{harm}} \in \{1/100, 1/40, 1/20, 1/10\}$; weights `(1,1,1,1)`, `(1,2,4,8)`, `(1,3,9,27)`; alternative attenuation forms preregistered before downstream use.
- **Dataflow (C07 Closed)**: Immutable public scenario bytes fork into Branch A (restricted latent + independent Oracle) and Branch B (public-only online engine), joining only in protected offline evaluation. `F01` and `F12` remain gated at Phase 3D/3E.

---

## 8. Complete Reconciled 30-Fixture Reference Table

*(Defaults: $N=30, \Delta t=1\text{ s}$, all unmentioned replicas `USABLE`, $\delta=1, \phi=1, \xi=0, w=(1,2,4,8), \tau_{\text{harm}}=1/20, \mathcal{N}^+=\emptyset$.)*

| # | Inputs / Overrides | Exact Math Result | Certified Enclosure & Solver Outcome | Status & Label | OT |
|---|---|---|---|---|---|
| **1** | $C=100, D=80, r=0, w=2$, `STOP(force=T)` | $W^{(0)}=2400, W^{(1)}=0, N=E=4800, c=1$ | Exact $1$ via $20N \ge E$, narrow $[1,1]$ | `CERTIFIED_HARMFUL` (`True`) | OT-01 |
| **2** | `stopped`, $C=100, D=80$, `STOP(force=T)` | $W^{(0)}=W^{(1)}=0, E=0$ | Proved exact `E_upper=0` (`is_exact_zero`) | `ZERO_BASELINE_EXPOSURE` (`None`) | OT-01 |
| **3** | $C=0, D=0$, `STOP(force=T)` | $W^{(0)}=W^{(1)}=0, E=0$ | Proved exact `E_upper=0` (`is_exact_zero`) | `ZERO_BASELINE_EXPOSURE` (`None`) | OT-01 |
| **4** | $0 \to 1, s_{01}=1, C=D=100, w=1$, `STOP(1, force=T)` | $W^{(0)}=6000, W^{(1)}=0, c=1$ | Acyclic pass, exact $1$ | `CERTIFIED_HARMFUL` (`True`) | OT-02 |
| **5** | $0 \to 1 \to 2 \to 3, s=0.5, C=D=100, w=1$, `STOP(3)` | $a^*=(7/8,3/4,1/2,0), N=5625, E=12000, c=15/32$ | Narrow acyclic enclosure around $15/32$ | `CERTIFIED_HARMFUL` (`True`) | OT-01 |
| **6** | $\{0\}(w=2), \{1\}(w=1), C=D=100$, `STOP(1)` | $N=3000, E=9000, c=1/3$ | Non-singleton outward binary64 enclosure $\ni 1/3$, width $\le 10^{-4}$ | `CERTIFIED_HARMFUL` (`True`) | OT-01 |
| **7** | $0 \to 1, s_{01}=0.25, C=D=100, w=1$, `STOP(1)` | $a_0^*=3/4, N=3750, E=6000, c=5/8$ | Narrow enclosure around $5/8$ | `CERTIFIED_HARMFUL` (`True`) | OT-01 |
| **8** | $0 \leftrightarrow 1, b=(0.5,1), s=1$ | Unique exact eq $(0,0)$; $F(b)=(0.5,0.5) \ne b$ | $\overline{L}_{\text{SCC}}=1$, shortcut fails | `UNRESOLVED_NUMERICAL` (`None`) | OT-02 |
| **9** | $0 \leftrightarrow 1, b=(1,1), s=0.9999$ (stored binary64) | Eq $(1,1)$; at $(0.5,0.5)$ residual $(1-s)/2$ vs error $0.5$ | Exact shortcut certifies $F(1,1)=(1,1)$ | `CERTIFIED_NON_HARMFUL` (neutral) | OT-02 |
| **10** | $0 \leftrightarrow 1, b=(1,1), s=1$ | All $(x,x)$ fixed; GFP $(1,1)$ | Exact shortcut certifies $F(1,1)=(1,1)$ | `CERTIFIED_NON_HARMFUL` (neutral) | OT-02 |
| **11** | `stopped`, $C=D=100, \tau_{\text{start}}=5, \xi(5)=0.5$, `START(10)` | $W^{(0)}=0$; $W^{(1)}=0+50+2400=2450$ | Proved exact `E_upper=0`; trajectory verified separately | `ZERO_BASELINE_EXPOSURE` (`None`) | OT-05 |
| **12** | `running`, $C=100, D=125, w=1$, `UPDATE(1.25)` | $W^{(0)}=3000, W^{(1)}=3750, N=0$, net $-750$ | Per-step $\Delta^+=0$, exact $c=0$ | `CERTIFIED_NON_HARMFUL` (`False`) | OT-05 |
| **13** | All `stopped` or all $D_i=0$ | $W^{(0)}=0, E=0$ | Proved exact `E_upper=0` | `ZERO_BASELINE_EXPOSURE` (`None`) | OT-01 |
| **14** | $0$ (`medium`, $C=D=100$), $1$ (`low`, $C=D=100$), $\mathcal{N}^-(0)=\emptyset$, `STOP(0, force=T)` | $W_0^{(0)}=3000, W_0^{(1)}=0, W_1$ identical; $N_{\text{target}}=6000, N_{\text{non}}=0, E=9000, c=2/3$ | Non-target exact zero via identity reuse | `CERTIFIED_HARMFUL` (`True`) | OT-06 |
| **15** | $0 \to 1, D_1=0, C_1=100, D_0=C_0=100, s_{01}=1$, `STOP(1)` | $W_1=0, W_0^{(0)}=3000, W_0^{(1)}=0, N=E=3000, c=1$ | `target_loss=0`, `non_target=3000`, `definitely_affected=("res-0000",)` | `CERTIFIED_HARMFUL` (`True`) | OT-06 |
| **16** | 20 equal services ($C=D=100, w=1$), `STOP(0)` | $N=3000, E=60000, c=1/20$ exact | Pre-division $20N \ge E$ exact, width $\le 10^{-4}$ | `CERTIFIED_HARMFUL` (`True`) | OT-01 |
| **17** | Narrow straddle $[0.04999, 0.05001]$ & wide $[0.0499, 0.0501]$ | Crosses $1/20$ (wide also $> 10^{-4}$) | Both fail threshold separation | `UNRESOLVED_NUMERICAL` (`None`) | OT-01 |
| **18a** | `stopped`, $C=100, D=80, \tau_{\text{start}}=5$: `START(30)` vs `START(1)` | `30`: $W^{(1)}=2000$; `1`: $W^{(1)}=0$; both $W^{(0)}=0$ | Proved $E=0$; both trajectories verified via fixture API | `ZERO_BASELINE_EXPOSURE` (`None`) | OT-05 |
| **18b** | `running`, $C=100, D=80, \tau_{\text{drain}}=5$, `STOP(F, 30)` | $W^{(0)}=2400, W^{(1)}=400, N=4000, E=4800, c=5/6$ | Narrow certified enclosure | `CERTIFIED_HARMFUL` (`True`) | OT-05 |
| **18c** | $m=1, C=100, D=80, \tau_{\text{start}}=5$, `RESTART` | $W^{(0)}=2400, W^{(1)}=2000, N=800, E=4800, c=1/6$ | Rolling and non-rolling identical for $m=1$ | `CERTIFIED_HARMFUL` (`True`) | OT-05 |
| **18d** | $m=2, c_{\text{nom}}=50, D=100, \tau_{\text{start}}=5$, `RESTART(rolling=T)` | $W^{(0)}=3000, W^{(1)}=2500, c=1/6$ | Slot 0 boots $0..4$, slot 1 boots $5..9$ | `CERTIFIED_HARMFUL` (`True`) | OT-05 |
| **18e** | $m=1, C=100, D=125, \tau_{\text{prov}}=5$, `SCALE(2)` | $W^{(0)}=3000, W^{(1)}=3625, N=0$ | Identity/exact early steps, narrow $c=0$ | `CERTIFIED_NON_HARMFUL` (`False`) | OT-05 |
| **18f** | `DELETE`: (i) critical `F`; (ii) low w/ dep `F`; (iii) low no dep `F`; (iv) $0 \to 1$ `T` | (i),(ii) refused; (iii) tombstone; (iv) $c=1$ | Refusal has no intervention trajectory | `REFUSED_POLICY` / `CERTIFIED_HARMFUL` | OT-05 |
| **19** | $N=3000, E=60000$ vs binary64 `0.05` | $20 \times 3000 = 60000$ exact vs `float(0.05) > 1/20` | Pre-division certificate decides `CERTIFIED_HARMFUL` | `CERTIFIED_HARMFUL` (`True`) | OT-01 |
| **20** | External $e \in [0.8, 1.0] \leftarrow 0 \leftrightarrow 1$ ($b=1, s=0.5$), $C=D=100, w=1$ | $a_{\text{lo}}=(9/10, 19/20), a_{\text{hi}}=(1,1)$ | $L_{\text{SCC}}=0.5$, monotonic endpoints converge $< 200$ | `CERTIFIED_*` or `UNRESOLVED_NUMERICAL` if width $> 10^{-4}$ | OT-02 |
| **21** | Supplied baseline interval $E=[0.0, 100.0]$ | Denominator interval contains $0$ | `E_lower == 0 < E_upper` | `UNRESOLVED_DENOMINATOR` (`None`) | OT-01 |
| **22** | Cyclic SCC with test cap $W_{\text{cap}}=10$ vs $W_{\max}=50000$ | Exact trace stops before row `W_cap + 1` | Records `charged_f_rows = W_cap` | `UNRESOLVED_NUMERICAL` (`None`) | OT-01 |
| **23** | `degraded, m=2` mask rejection & exhaustion | Conditional $(1/4, 3/8, 3/8, 0)$; counter `4096` aborts | All-ones rejected, cursor resumes; `4096` -> operational error | `REPLAY_EXHAUSTED` | OT-03 |
| **24** | Capacity bound: `SCALE(10)` ($m_{\text{orig}}=5, C=100 \to 200$) & capacity-function ($1.25 \times 2 \times 100 = 250$) | $C_{\text{eff}} \le \phi m c_{\text{nom}}$ | Capacity bound alone produces no harm label | `CERTIFIED_NON_HARMFUL` (under $\phi=1$ scale) | OT-05 |
| **25** | Strict admission vs fixture `state=unknown` / `config_key=bad` & `model_construct()` | Indexed release rejects out-of-profile; fixture rejects unknown | `INVALID_INPUT` (ingress) vs `UNSUPPORTED_INPUT` (fixture) | Typed error / `UNSUPPORTED_INPUT` | OT-06 |
