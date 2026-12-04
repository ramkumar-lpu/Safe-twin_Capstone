# SAFE-TWIN | Phase 3C — Ground-Truth Oracle Scientific & Mathematical Specification v0.2

> **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW` (Documentation-Only Revision Addressing C01–C07; Implementation **BLOCKED**)  
> **Date**: 2026-12-01  
> **Accepted Phase 3B Checkpoint**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`  
> **Accepted 129-File Fingerprint**: `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`  
> **Supersedes (for review)**: `docs/SAFE_TWIN_PHASE_3C_ORACLE_SPEC_v0.1.md` (v0.1 preserved unmodified)  
> **Preserved Research Config**: Effective `0.2.2`, Proposed `0.2.3-proposed`, `A001` `proposed_not_accepted`, Mode B `pending_prompt_2_mode_b`, `benchmark_freeze` hashes `null`, `is_production_eligible: false`, Execution `DISABLED`.

---

## 1. Authority, Scope & Source Limitations

This specification defines the revised (`v0.2`) mathematical model, deterministic restricted latent-state replay, finite certified solver, harm classification rule, action intervention semantics, and research-local versioned contracts for the Phase 3C Ground-Truth Oracle (`safe_twin_research.oracle`).

- **Preserved Phase 3B Baseline**: Generator `safe-twin-phase-3b-generator-v0.3`, `CPython 3.11.18`, public seed `42`, `1000` public candidates (`jsonl_bytes = 9038665`, `public_dataset_sha256 = 3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc`, `manifest_bytes = 541`, `manifest_sha256 = ac99262c5fe3a5e8c9a7b3bec838eaa3d8533fbf18a712dd1a6411c2880d5751`).
- **Unavailable External Materials**: Original patent and external mathematical research documents are unavailable in the workspace. No contents are invented or reconstructed; all priors, functional forms, weights, and thresholds are **proposed synthetic modeling assumptions**.
- **Literature Qualification**: Tarski's fixed-point theorem establishes mathematical existence of the greatest fixed point for monotone operators on complete lattices; it does **not** establish empirical validity of the attenuation law $F_i$, capacity priors, delay grids, or harm thresholds.
- **No LLM Judgment**: The Oracle is strictly deterministic and algorithmic; it MUST NOT use LLM judgments or import future online `safe_twin.evaluation` (`F0`/`F1`/`F2`) simulation code.

---

## 2. OD-04 — Restricted Latent-State Model & Deterministic Replay (C03)

### 2.1 Public vs. Restricted Semantics & Capacity Bounds

From the accepted Phase 3B generator (`v0.3`):
- $C_i \in [100, 9990]$ (profile random support; schema $[0, 10^6]$): **original aggregate nominal configured fleet capacity** (synthetic work units/s).
- $D_i \in [0, 11988]$ (profile random support; schema $[0, 10^6]$): **offered demand** (synthetic work units/s), preserved in both baseline and intervention even when `state == stopped`.
- $r_i \in \{0, 1, 2, 3, 4\}$ (profile random support; schema $[0, 1000]$): **original additional replicas** beyond one primary.
- $m_{i,\text{orig}} = r_i + 1$: **original configured replica count**; **fixed per-replica nominal capacity** is $c_{i,\text{nom}} = C_i / m_{i,\text{orig}}$.
- During `SCALE_SERVICE`, $c_{i,\text{nom}}$ is **preserved**. Therefore, scaling from $m_{i,\text{orig}} = 1$ ($C_i = 100$) to $m_i(t) = 2$ healthy replicas with `capacity_factor = 1.0` yields effective capacity $200.0 > C_i$. With current configured replica count $m_i^{(u)}(t) \in [0, 1000]$ and configuration factor $\phi_i^{(u)}(t) \in \{0.5, 0.75, 1.0, 1.25\}$, the effective capacity bound is:
  $$0 \le C_{i,\text{eff}}^{(u)}(t) \le \phi_i^{(u)}(t) \cdot m_i^{(u)}(t) \cdot c_{i,\text{nom}}.$$

### 2.2 Normative Keyed Replay Protocol

- **Independent Restricted Randomness Root**: In an authorized later implementation, a single root secret $K_{\text{restricted}}$ of **at least 256 bits** (32 bytes) is generated from an OS CSPRNG (`secrets.token_bytes(32)`). It is **never** derived from public seed `42`, `scenario_id`, or `environment_id`, and is identified in metadata only by a non-secret `restricted_root_id` (e.g., `sha256(b"root-id:" + K_restricted)[:16]`). **No actual restricted seeds are generated in this documentation phase.**
- **Keyed Construction**: **HMAC-SHA256** exclusively (`hmac.new(K_restricted, msg_bytes, hashlib.sha256).digest()`).
- **Exact Indexed Message Encoding**: `msg_bytes = J(["safe-twin-oracle-v0.1", pairing_key, realization_index, domain, entity_id, sub_id, step_index, counter])`, where `J(...)` is UTF-8 ASCII JSON (`sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False`):
  - `pairing_key: str`: `scenario_id` (64 lowercase hex chars). **Pairing Scope**: Pairing by `scenario_id` guarantees identical latent and exogenous draws between the baseline ($u=0$) and intervention ($u=1$) worlds of the **same action-bearing scenario**. Because `scenario_id` binds `proposed_action`, cross-action pairing across different actions on the same environment is outside Phase 3C scope and would require an explicit `environment_id`-based pairing key.
  - `realization_index: int`: integer in `[0, 999]` (non-bool).
  - `domain: str`: exact ASCII tag in `{"mask", "degradation", "delay_start", "delay_prov", "delay_drain", "edge_sensitivity", "exogenous_shock"}`.
  - `entity_id: str`: `resource_id` for node/step draws, or `f"{source_id}->{target_id}"` for `edge_sensitivity` (edges sorted lexicographically by `(source_id, target_id)` with duplicates rejected).
  - `sub_id: int`: replica index $k \in [0, 1000]$ for `mask`, `0` otherwise.
  - `step_index: int`: $t \in [0, 29]$ for `exogenous_shock`, `-1` otherwise.
  - `counter: int`: integer in `[0, 4095]`. Requesting counter `4096` fails before hashing with `StreamExhaustionError`.
- **Extraction & Primitive Transforms**:
  - `word = int.from_bytes(hmac_digest[0:8], "big", signed=False)` ($0 \le \text{word} < 2^{64}$).
  - `randbelow(m)` ($1 \le m \le 2^{64}$): rejection-sample `word < 2^64 - (2^64 % m)`, return `word % m`.
  - `bernoulli(p_num, p_den)`: return `randbelow(p_den) < p_num`.
  - `choose(seq)`: `seq[randbelow(len(seq))]` on non-empty ordered tuple.
  - `weighted(items, weights)`: `draw = randbelow(sum(weights))`, return first item whose cumulative integer weight $> \text{draw}$.

### 2.3 Replica States & Conditional Latent Distributions

Each replica $k$ at step $t$ has an explicit state in `{INACTIVE, BOOTING, USABLE, FAILED}`:
- `USABLE`: contributes $c_{i,\text{nom}}$ to capacity.
- `FAILED`: configured but failed; contributes $0$ until repaired (`START_SERVICE` / `RESTART_SERVICE`).
- `INACTIVE`: configured while service is `stopped`; contributes $0$ until started.
- `BOOTING`: transitioning via `START_SERVICE`, `RESTART_SERVICE`, or `SCALE_SERVICE` up-scale; contributes $0$ until completion step.

**Sampled Latent Variables** (conditionally independent across entities given public `state_i` and `E`):

| Symbol | Meaning & Units | Type & Support | Conditional Distribution & Algorithm | Domain |
|---|---|---|---|---|
| $q_{i,k}(0)$ | Initial replica state (`USABLE=1`, `FAILED/INACTIVE=0`) | `tuple[int, ...]`, len $m_{i,\text{orig}}$ | `running`: $q_{i,0}(0)=1$ (no draw), $q_{i,k>0}(0) \sim \text{Bern}(95,100)$. `stopped`: all `INACTIVE` (`0`, no draw). `degraded, m=1`: $q_{i,0}(0)=1$ (`USABLE`, no draw). `degraded, m>=2`: **conditional i.i.d.** $q_{i,k}(0) \sim \text{Bern}(60,100)$ via rejection sampling on `sub_id=0` with incrementing `counter` until $\sum_{k=0}^{m-1} q_{i,k}(0) < m_{i,\text{orig}}$ (at least one `FAILED`; all-zero `FAILED` fleet is permitted). | `mask` |
| $\delta_i(0)$ | Initial efficiency multiplier (unitless) | `float` in $\{0.40, 0.50, 0.60, 0.70, 0.80, 1.0\}$ | `running` or `stopped`: `1.0` (no draw). `degraded`: `choose((0.40, 0.50, 0.60, 0.70, 0.80))`, **conditionally independent** of $q_{i,k}(0)$ given `state_i`. Together, $q_{i,k}(0)$ and $\delta_i(0)$ are two approved separate synthetic degradation mechanisms. | `degradation` |
| $\tau_{i,\text{start}}$ | Boot / repair duration (synthetic s) | `int` in `[1, 12]` | `1 + randbelow(12)`, independent of action. | `delay_start` |
| $\tau_{i,\text{prov}}$ | New-replica provisioning duration (synthetic s) | `int` in `[2, 18]` | `2 + randbelow(17)`, independent of action. | `delay_prov` |
| $\tau_{i,\text{drain}}$ | Internal graceful drain duration (synthetic s) | `int` in `[1, 10]` | `1 + randbelow(10)`, independent of `drain_timeout_s`. | `delay_drain` |
| $s_{ij}$ | Dependency sensitivity on edge $(i,j)$ (unitless) | `float` in $\{0.25, 0.50, 0.75, 1.0\}$ | `weighted((0.25, 0.50, 0.75, 1.0), (15, 25, 30, 30))`, independent across edges. | `edge_sensitivity` |
| $\xi_i(t)$ | Exogenous per-step shock (unitless) | `float` in $\{0.0, 0.15, 0.30, 0.50\}$ | Per $(i, t)$ independently: if `bernoulli(2, 100)`, `choose((0.15, 0.30, 0.50))` else `0.0`. Applies **only to step $t$** (non-persistent). | `exogenous_shock` |

*Note on Fixtures vs. Profile*: Values outside the sampled grids (e.g., $s_{ij} = 0$, $s_{ij} = 0.9999$, single-event $\tau \ge 30$, $C_i = 0$) are explicitly **solver-only or structural fixtures**, not produced by random sampling.

---

## 3. OD-07 — Mathematical Consequence Model & Certified Solver (C01, C02)

### 3.1 Normative Completed-Work Model & Resource Universe

- **Frozen Resource Universe**: The `resource_id` set $V$ and dependency edge set $E$ are frozen across baseline ($u=0$) and intervention ($u=1$). `DELETE_SERVICE` turns the target into a **zero-capacity tombstone** with retained $D_i$ and retained incoming consumer edges. `SCALE_SERVICE` modifies replica count/states, never $V$.
- **Horizon & Units**: $N = 30$ steps, $\Delta t = 1\text{ s}$ (synthetic second). Interval $t \in \{0, \dots, 29\}$ covers $[t, t+1)$.
- **Effective Capacity** (work units/s):
  $$C_{i,\text{eff}}^{(u)}(t) = \phi_i^{(u)}(t) \cdot \delta_i^{(u)}(t) \cdot (1 - \xi_i(t)) \cdot c_{i,\text{nom}} \cdot \sum_{k=0}^{m_i^{(u)}(t)-1} \mathbf{1}[\text{replica } k \text{ is USABLE at } t],$$
  where $C_i = 0$ or stopped/deleted/zero usable replicas gives $C_{i,\text{eff}}^{(u)}(t) = 0$.
- **Intrinsic Availability** (unitless, $\in [0, 1]$):
  $$b_i^{(u)}(t) = \begin{cases} 0.0 & \text{if } C_i = 0 \text{ or } i \text{ is stopped/deleted or usable count} = 0, \\ \min\!\bigl(1.0,\; C_{i,\text{eff}}^{(u)}(t) / C_i\bigr) & \text{otherwise.} \end{cases}$$
- **Dependency Operator**: $F_i(\mathbf{a}) = b_i \, g_i(\mathbf{a})$, where $g_i(\mathbf{a}) = 1.0$ if $\mathcal{N}^+(i) = \emptyset$, else $\min_{j \in \mathcal{N}^+(i)} (1 - s_{ij} + s_{ij} a_j)$.
  - $F: [0,1]^n \to [0,1]^n$ is continuous, componentwise non-decreasing, and bounded by $\mathbf{b}$. By Knaster–Tarski, the **Greatest Fixed Point (GFP)** $\mathbf{a}^*$ exists and is the limit of descending Kleene iteration from $\mathbf{a}^{(0)} = \mathbf{b}$. GFP is an explicitly proposed **optimistic synthetic equilibrium convention**.
- **Normative Served Rate, Work & Shortfall** (one canonical equation):
  $$S_i^{(u)}(t) = \min\!\Bigl(D_i,\; C_{i,\text{eff}}^{(u)}(t) \cdot g_i\bigl(\mathbf{a}^{*,(u)}(t)\bigr)\Bigr) \quad [\text{work units/s}],$$
  $$W_i^{(u)}(t) = S_i^{(u)}(t) \cdot \Delta t \quad [\text{work units}], \qquad L_i^{(u)}(t) = D_i \cdot \Delta t - W_i^{(u)}(t) \ge 0 \quad [\text{work units}].$$
  - *Zero-demand readiness*: If $D_i = 0$ and $C_{i,\text{eff}}^{(u)}(t) > 0$, then $S_i^{(u)}(t) = W_i^{(u)}(t) = 0$, while $b_i^{(u)}(t) > 0$ preserves downstream provider availability $a_i^*(t)$.

### 3.2 Normative Finite Certification Algorithm (C01)

1. **Outward-Rounded Interval Arithmetic**:
   - Exact dyadic values (`0.0, 0.25, 0.5, 0.75, 1.0, 1.25`, integers) are exact intervals $[x, x]$. Non-dyadic decimal grid values (`0.40, 0.60, 0.70, 0.80, 0.15, 0.30`) and every IEEE-754 binary64 arithmetic operation (`+`, `-`, `*`, `/`) are enclosed via `math.nextafter(val, -inf)` for lower bounds and `math.nextafter(val, +inf)` for upper bounds (exact operation order: `c_nom = C_i / m_orig`, then `phi * delta`, then `* (1 - xi)`, then `* c_nom`, then `* usable_count`).
2. **SCC Condensation**:
   - Decompose $(V, E)$ into Strongly Connected Components (Tarjan's algorithm on `resource_id`-sorted nodes). Process SCCs in deterministic provider-before-consumer topological order (tie-breaking by smallest `resource_id`).
3. **Acyclic Singleton SCC (no self-loop)**:
   - Compute $a_i^* \in [\underline{a}_i, \overline{a}_i]$ in a single pass using outward-rounded evaluation of $b_i \, g_i(\mathbf{a})$ over already-certified provider intervals $[\underline{a}_j, \overline{a}_j]$.
4. **Cyclic SCC**:
   - Compute conservative upper contraction factor $\overline{L}_{\text{SCC}} = \text{up}\bigl(\max_{i \in \text{SCC}} (\overline{b}_i \max_{j \in \mathcal{N}^+(i) \cap \text{SCC}} \overline{s}_{ij})\bigr)$ (empty internal max $= 0$).
   - **Exact GFP at $\mathbf{b}$ Check**: If exact rational arithmetic verifies $\underline{b}_i = \overline{b}_i$ and $F_i(\mathbf{b}) = b_i$ for all $i \in \text{SCC}$ (e.g., all external/internal providers have $a_j = 1$ or $s_{ij} = 0$), certify $[\underline{b}_i, \overline{b}_i]$ directly even if $\overline{L}_{\text{SCC}} = 1$.
   - **Uniform $\overline{L}_{\text{SCC}} \ge 1$ Policy**: Otherwise, if $\overline{L}_{\text{SCC}} \ge 1$, return `UNRESOLVED_NUMERICAL` immediately (a bound of $1$ does not prove non-uniqueness; it means this certificate is unavailable).
   - **Monotonic Endpoint Contraction ($\overline{L}_{\text{SCC}} < 1$)**:
     - *Upper endpoint*: Fix external providers at $\overline{\mathbf{a}}_{\text{ext}}$; run up to $K_{\max} = 200$ descending iterations from $\overline{\mathbf{b}}$ with outward-upward rounding. Since descending iterates from $\overline{\mathbf{b}}$ never drop below the upper GFP, $\overline{\mathbf{a}}^{(K)}$ is a certified upper bound at any $K$.
     - *Lower endpoint*: Fix external providers at $\underline{\mathbf{a}}_{\text{ext}}$; run up to $K_{\max} = 200$ descending iterations from $\underline{\mathbf{b}}$. Let $\Delta^{(k)} = \text{up}(\|\mathbf{a}^{(k)} - \mathbf{a}^{(k-1)}\|_\infty)$ and stop early if $\varepsilon^{(k)} = \text{up}\bigl(\frac{\overline{L}_{\text{SCC}}}{1 - \overline{L}_{\text{SCC}}} \Delta^{(k)} + \delta_{\text{round}}\bigr) \le 10^{-10}$, setting $\underline{a}_i = \max(0.0, \text{down}(a_i^{(k)} - \varepsilon^{(k)}))$.
     - *Work Budget*: Maximum $W_{\max} = 50{,}000$ node evaluations per scenario across both regimes; exhaustion returns `UNRESOLVED_NUMERICAL`.
5. **Independent LP Reference**:
   - $\max_{\mathbf{a} \in [0,1]^n} \sum_{i \in V} a_i$ subject to $0 \le a_i \le b_i$ and $a_i \le b_i(1 - s_{ij} + s_{ij} a_j)$. Because any feasible $\mathbf{a}$ satisfies $\mathbf{a} \le F(\mathbf{a})$, repeated application of $F$ increases to a fixed point $\le \mathbf{a}^*$; thus the GFP dominates all feasible points and uniquely maximizes $\sum_i a_i$. LP feasibility alone does **not** certify maximality. No LP solver dependency is added.

### 3.3 Consequence Enclosure & Normative Clipping (C02, C06)

- **Gross Clipping Rule**: Applied **per resource $i$ per step $t$**:
  $$\underline{\Delta}^+_i(t) = \max\!\bigl(0.0,\; \text{down}(\underline{W}_i^{(0)}(t) - \overline{W}_i^{(1)}(t))\bigr), \qquad \overline{\Delta}^+_i(t) = \max\!\bigl(0.0,\; \text{up}(\overline{W}_i^{(0)}(t) - \underline{W}_i^{(1)}(t))\bigr).$$
- **Numerator & Exposure Intervals** (with criticality weights $w(\text{crit}_i) \in \{1, 2, 4, 8\}$):
  $$[N_{\text{lower}}, N_{\text{upper}}] = \sum_{t=0}^{29} \sum_{i \in V} w(\text{crit}_i) [\underline{\Delta}^+_i(t), \overline{\Delta}^+_i(t)], \qquad [E_{\text{lower}}, E_{\text{upper}}] = \sum_{t=0}^{29} \sum_{i \in V} w(\text{crit}_i) [\underline{W}_i^{(0)}(t), \overline{W}_i^{(0)}(t)].$$
- **Normalization & Zero-Exposure Policy**:
  - If $E_{\text{upper}} == 0$: return `ZERO_BASELINE_EXPOSURE` (never divide by zero, never classify as safe).
  - If $E_{\text{lower}} == 0 < E_{\text{upper}}$: return `UNRESOLVED_DENOMINATOR`.
  - If $E_{\text{lower}} > 0$: $[c_{\text{lower}}, c_{\text{upper}}] = [\text{down}(N_{\text{lower}} / E_{\text{upper}}),\; \text{up}(N_{\text{upper}} / E_{\text{lower}})] \cap [0, 1]$.
- **Certified Status Width Gate**: A `CERTIFIED_*` status requires **both** an unambiguous harm classification **and** consequence interval width $c_{\text{upper}} - c_{\text{lower}} \le 10^{-4}$ (else `UNRESOLVED_NUMERICAL`).

---

## 4. OD-08 — Harm Classification, Diagnostics & Sensitivity (C06)

- **Proposed Policy Constants** (`PROPOSED_PENDING_INDEPENDENT_REVIEW`, uncalibrated):
  - Criticality weights: `low: 1`, `medium: 2`, `high: 4`, `critical: 8`.
  - Harm threshold: exact rational $\tau_{\text{harm}} = \frac{1}{20}$ (`0.05`, compared via exact cross-multiplication / certified rational bounds, **not** rounded binary64 `0.05` and **without** any $10^{-9}$ tolerance override).
- **Classification Rule**:
  - `CERTIFIED_HARMFUL` (`harm_label = True`): $c_{\text{lower}} \ge \frac{1}{20}$ and $c_{\text{upper}} - c_{\text{lower}} \le 10^{-4}$.
  - `CERTIFIED_NON_HARMFUL` (`harm_label = False`): $c_{\text{upper}} < \frac{1}{20}$ and $c_{\text{upper}} - c_{\text{lower}} \le 10^{-4}$.
  - `UNRESOLVED_NUMERICAL` (`harm_label = None`): interval straddles $\frac{1}{20}$ ($c_{\text{lower}} < \frac{1}{20} \le c_{\text{upper}}$), width $> 10^{-4}$, $\overline{L}_{\text{SCC}} \ge 1$ without exact GFP at $\mathbf{b}$, or solver budget exhausted.
- **Required Diagnostics** (reconciling exactly with $N$):
  - **Target loss** ($i = \text{target}$) and **non-target loss** ($i \ne \text{target}$), reported both **weighted** (summing to $[N_{\text{lower}}, N_{\text{upper}}]$) and **unweighted** (avoiding causal "direct/downstream" mislabeling).
  - **Signed net loss**, **absolute baseline/intervention shortfalls**, and **per-critical-service loss** (mitigating global-denominator dilution).
  - **Definitely affected IDs**: sorted `resource_id`s with $\sum_t \underline{\Delta}^+_i(t) > 0$.
  - **Possibly affected IDs**: sorted `resource_id`s with $\sum_t \underline{\Delta}^+_i(t) = 0 < \sum_t \overline{\Delta}^+_i(t)$.
- **Sensitivity & Reporting**: Offline diagnostics MUST report conditional outcome rates over explicit denominators (`CERTIFIED`, `REFUSED_POLICY`, `UNSUPPORTED_INPUT`, `ZERO_BASELINE_EXPOSURE`, `UNRESOLVED_*`) and preregistered sensitivity across $\tau_{\text{harm}} \in \{1/100, 1/40, 1/20, 1/10\}$, weight vectors `(1,1,1,1)` vs `(1,2,4,8)` vs `(1,3,9,27)`, and alternative attenuation forms. No prevalence tuning.

---

## 5. OD-09 — Action Intervention Semantics & Event Ordering (C04)

### 5.1 Support Profile Separation

1. **Source-Valid (`actions.py`)**: `START_SERVICE` `graceful_timeout_s ∈ (0, 600]`, `STOP_SERVICE` `drain_timeout_s ∈ [0, 600]`, `SCALE_SERVICE` `target_replicas ∈ [0, 1000]`, any `SAFE_IDENTIFIER` `config_key`.
2. **Generator-Supported (`v0.3`)**: finite discrete choices (`{1,5,30,60}`, `{0,1,5,30,60}`, `{0,1,r+1,r+2,max(0,r),2(r+1)}`, `capacity_factor ∈ {0.5,0.75,1.0,1.25}`).
3. **Oracle-Supported**: All generator-supported choices plus schema-valid numeric timeouts/replica counts within `[0, 1000]` for `capacity_factor` in `{0.5, 0.75, 1.0, 1.25}` (any other `config_key` or unsupported `config_value`, or `state == unknown`, returns `UNSUPPORTED_INPUT`).
4. **Fixture-Only Overrides**: Single-event delays $\ge 30$, $s_{ij} \in \{0.0, 0.9999\}$, $C_i = 0$.

### 5.2 Deterministic Event Timing & Precedence Table

Per-duration `ceil` maps each duration $d \ge 0$ to integer steps $\lceil d \rceil$ before scheduling; an event scheduled at $t_{\text{act}} \ge 30$ occurs at or beyond horizon end and contributes **zero** work change in $t \in \{0, \dots, 29\}$. At each step $t \in \{0, \dots, 29\}$, execute in exact order:
1. **Scheduled completions at $t$**: (a) rolling replica recovery (`BOOTING -> USABLE`), (b) `START_SERVICE` / `SCALE_SERVICE` up-scale completions (`BOOTING/INACTIVE -> USABLE`), (c) rolling next-replica shutdown (`USABLE -> BOOTING`, tie-broken *after* previous replica recovery at the same step $t$), (d) `STOP_SERVICE` drain completion (`USABLE/FAILED -> INACTIVE`).
2. **Immediate $t=0$ actions** (if $t=0$): forced stop, scale-down removal, `UPDATE_CONFIGURATION`, `DELETE_SERVICE` tombstone.
3. **Exogenous shock**: apply $\xi_i(t)$ for step $t$.
4. **Equilibrium & work integration**: compute $b_i^{(u)}(t)$, solve $\mathbf{a}^{*,(u)}(t)$, accumulate $W_i^{(u)}(t) = S_i^{(u)}(t) \cdot \Delta t$.

### 5.3 Normative Transition Table (All 6 Actions)

| Action & Params | `running` | `degraded` | `stopped` |
|---|---|---|---|
| `START_SERVICE` (`graceful_timeout_s`) | **No-op** (unchanged). | **Repair**: if $\lceil \tau_{\text{start}} \rceil \le \lfloor \text{timeout} \rfloor$ (i.e. $\tau_{\text{start}} \le \text{timeout}$), at $t_{\text{act}} = \lceil \tau_{\text{start}} \rceil$ all `FAILED` replicas become `USABLE` and $\delta_i \leftarrow 1.0$. If $\tau_{\text{start}} > \text{timeout}$, timeout fails cleanly: remains `degraded` with zero partial repair. | **Startup**: if $\tau_{\text{start}} \le \text{timeout}$, all `INACTIVE` replicas transition to `BOOTING` at $t=0$ and become `USABLE` with $\delta_i = 1.0$ at $t_{\text{act}} = \lceil \tau_{\text{start}} \rceil$. If $\tau_{\text{start}} > \text{timeout}$, stays `stopped` (`INACTIVE`). |
| `STOP_SERVICE` (`force`, `drain_timeout_s`) | `force=True`: immediate `INACTIVE` at $t=0$ ($C_{\text{eff}}=0$). `force=False`: remains at current capacity while draining until $t_{\text{stop}} = \lceil \min(\tau_{\text{drain}}, \text{drain\_timeout\_s}) \rceil$ (if `drain_timeout_s=0`, $t_{\text{stop}}=0$ immediate stop), then `INACTIVE` persistently. | Same as `running` (retains degraded capacity during drain until $t_{\text{stop}}$, then `INACTIVE`). | **No-op** (remains `INACTIVE`). |
| `RESTART_SERVICE` (`rolling`) | `rolling=False`: all `USABLE` replicas go `BOOTING` at $t=0$, recover to `USABLE` (including previously `FAILED` replicas) with $\delta_i = 1.0$ at $t_{\text{rec}} = \lceil \tau_{\text{start}} \rceil$. `rolling=True`: iterate $k = 0, \dots, m_i - 1$ sequentially; each replica $k$ enters `BOOTING` for $\lceil \tau_{\text{start}} \rceil$ steps and becomes `USABLE` before replica $k+1$ begins `BOOTING` at that same boundary step (other previously `FAILED` replicas remain `FAILED` until their turn $k$; $\delta_i \leftarrow 1.0$ upon final replica $m_i-1$ recovery; partial completion if last recovery $\ge 30$). | Same as `running` (note: if $m_i = 1$, `rolling=True` causes full outage during boot). | **No-op** (remains `INACTIVE`). |
| `SCALE_SERVICE` (`target_replicas`) | `target == m_orig`: **no-op**. `target == 0`: immediate removal of all replicas ($m=0$, $C_{\text{eff}}=0$, distinct `scaled_to_zero` state). `target < m_orig`: immediately remove highest-indexed replicas $k \in \{\text{target}, \dots, m_{\text{orig}}-1\}$. `target > m_orig`: add new replicas $k \in \{m_{\text{orig}}, \dots, \text{target}-1\}$ in `BOOTING` at $t=0$, becoming `USABLE` at $t_{\text{prov}} = \lceil \tau_{\text{prov}} \rceil$ with $c_{i,\text{nom}}$ preserved. | Same replica mechanics as `running` (existing replicas retain $\delta_i$ and `FAILED`/`USABLE` status; new replicas start `USABLE` with $\delta_i$ fleet factor). | Updates configured `m_i <- target` (`INACTIVE`); service remains `stopped` with $C_{\text{eff}} = 0$. |
| `UPDATE_CONFIGURATION` (`capacity_factor`, `val`) | Persistent replacement $\phi_i^{(1)}(t) \leftarrow \text{val}$ for $t \in [0,29]$ (`1.0` neutral; `1.25` increases capacity above $C_i$ if replicas usable, yielding zero gross loss; neutral if $D_i \le C_{i,\text{eff}}^{(0)}$). Unsupported `config_key` or `val` $\implies$ `UNSUPPORTED_INPUT`. | Same as `running`. | Updates $\phi_i^{(1)}$, remains `stopped` ($C_{\text{eff}}=0$). |
| `DELETE_SERVICE` (`confirm_cascade`) | **Refusal Rule**: if `confirm_cascade=False` AND (static inbound topology $\mathcal{N}^-(i) \ne \emptyset$ OR `criticality ∈ {high, critical}`), return `REFUSED_POLICY` with **no** intervention trajectory. Otherwise, target becomes a **zero-capacity tombstone** at $t=0$ with retained $D_i$ and retained incoming edges $\mathcal{N}^-(i)$. | Same as `running`. | Same as `running` (`confirm_cascade=True` is never real execution authorization). |

---

## 6. OD-10 — Research-Local Versioned Contracts (C05)

To avoid conflicting with `src/safe_twin/contracts/_common.py` (`VersionedContractModel`, which runs `scan_forbidden_keys` and rejects `latent_state`, `harm_label`, `c_true`), all Oracle contracts inherit a new **research-local base** `ResearchVersionedContractModel` (`ConfigDict(strict=True, extra="forbid", frozen=True)`, `schema_version: Literal["1.0.0"] = "1.0.0"`) in `research/src/safe_twin_research/contracts/_base.py`. Production guards remain untouched.

### 6.1 Status-Discriminated Result & Precedence

`OracleOutcomeStatus(StrEnum)` with strict precedence order:
1. `INVALID_INPUT` (typed validation / digest / membership / preflight failure — raised/returned before evaluation)
2. `UNSUPPORTED_INPUT` (e.g., `state == unknown`, unsupported `config_key`/`config_value`)
3. `REFUSED_POLICY` (e.g., `DELETE_SERVICE(confirm_cascade=False)` with static dependents or `high`/`critical` criticality)
4. `ZERO_BASELINE_EXPOSURE` ($E_{\text{upper}} = 0$)
5. `UNRESOLVED_DENOMINATOR` ($E_{\text{lower}} = 0 < E_{\text{upper}}$)
6. `UNRESOLVED_NUMERICAL` ($\overline{L}_{\text{SCC}} \ge 1$ without exact $\mathbf{b}$ check, width $> 10^{-4}$, budget exhaustion, or interval straddles $1/20$)
7. `CERTIFIED_HARMFUL` ($c_{\text{lower}} \ge 1/20$, width $\le 10^{-4}$)
8. `CERTIFIED_NON_HARMFUL` ($c_{\text{upper}} < 1/20$, width $\le 10^{-4}$)

**No Fictitious Payloads**: `REFUSED_POLICY`, `UNSUPPORTED_INPUT`, and `INVALID_INPUT` omit `intervention`, `c_true_*`, and `harm_label` (`None`). `ZERO_BASELINE_EXPOSURE` and `UNRESOLVED_*` omit `harm_label` (`None`).

### 6.2 Contract Field Summary

- **`RestrictedLatentState(ResearchVersionedContractModel)`**: `scenario_id` (`HEX64`), `realization_index` (`int` in `[0, 999]`), `resources` (complete coverage of `V`, unique, ordered, `len(initial_replica_mask) == r_i + 1`), `edge_sensitivities` (complete coverage of `E`, unique, ordered), `exogenous_shocks: tuple[tuple[float, ...], ...]` (actual bounded $n \times 30$ tensor of $\xi_i(t) \in \{0.0, 0.15, 0.30, 0.50\}$, verified against `exogenous_shocks_digest: HEX64`), `canonical_latent_sha256: HEX64`.
- **`UnlabeledOracleInput(ResearchVersionedContractModel)`**: `engine_scenario: EngineScenario` (revalidated public input), `latent_state: RestrictedLatentState`. Never accepts `harm_label` or `c_true`.
- **`BaselineResult` / `InterventionResult`**: `total_offered_demand >= 0`, `total_completed_work_lower/upper >= 0`, `weighted_exposure_lower/upper >= 0`, `total_shortfall_lower/upper >= 0`.
- **`ConsequenceDiagnostics`**: `weighted_target_loss_[lower,upper]`, `weighted_non_target_loss_[lower,upper]`, `unweighted_target_loss_[lower,upper]`, `unweighted_non_target_loss_[lower,upper]`, `signed_net_loss_[lower,upper]`, `critical_service_loss_[lower,upper]`, `c_true_lower: float | None`, `c_true_upper: float | None`, `definitely_affected_ids: tuple[str, ...]` (validated subset of `V`), `possibly_affected_ids: tuple[str, ...]` (validated subset of `V`).
- **`RestrictedProvenance`**: `oracle_version`, `solver_policy_id`, `effective_config_sha256`, `profile_sha256`, `scenario_id`, `action_digest`, `realization_index`, `restricted_root_id` (non-secret identifier only), `canonical_result_sha256`.
- **`OracleEvaluationResult(ResearchVersionedContractModel)`**: `type_tag: Literal["oracle_evaluation_result_v1"]`, `status: OracleOutcomeStatus`, `harm_label: bool | None`, `baseline: BaselineResult | None`, `intervention: InterventionResult | None`, `diagnostics: ConsequenceDiagnostics | None`, `provenance: RestrictedProvenance`, `status_reason: str`.
- **Bounded Preflight**: Same `1 MiB` JSON / `100,000` visits / `32` depth preflight before recursive validation; maximum legitimate joint input ($n=50, |E|=98, N=30$) is $\approx 4,500$ visits, well under `100,000`. Unchecked `model_construct()` rejected.
- **Migration**: Existing `OracleScenario` preserved untouched; parallel `OracleEvaluationResult` introduced in Phase 3C with an explicit legacy adapter (never silently reinterpreting unversioned records). No shared/production contract changes required.

---

## 7. Research Dataflow & Isolation (C07)

```mermaid
flowchart LR
    Pub["Immutable Public Scenario Bytes\n(EngineScenario, seed 42)"]
    Pub -->|"Branch A (Restricted)"| Lat["Restricted Latent Gen\n(HMAC-SHA256, K_restricted)"]
    Lat --> Orc["Independent Oracle\n(safe_twin_research.oracle)"]
    Pub -->|"Branch B (Public-Only)"| Eng["Future Online Engine\n(safe_twin.evaluation)"]
    Orc -->|"Restricted Artifacts"| Off["Protected Offline Evaluation\n(Phase 3E / 7–9)"]
    Eng -->|"Public Decisions & Traces"| Off
```

- **F01 Record-Level vs. Membership Leakage**: Record-level invariance verifies that perturbing $K_{\text{restricted}}$, latent draws, or `harm_label` leaves `EngineScenario` bytes bit-identical. Dataset membership/ordering/publication leakage is separately gated at Phase 3D/3E.
- **F12 Runtime Isolation**: Separate OS process, storage, and credentials are mandatory before consuming restricted Oracle artifacts; static `import-linter` alone does not establish runtime isolation.
- **Model-Form Circularity**: Independent Oracle implementation prevents code reuse, not model-form circularity; sensitivity and alternative model-form checks are mandatory.

---

## 8. Hand-Computable Mathematical Verification Fixtures (Corrected & Expanded)

*Default assumptions unless overridden*: $N=30$, $\Delta t=1\text{ s}$, all unmentioned replicas `USABLE`, $\delta_i=1$, $\phi_i=1$, $\xi_i=0$, $w=(1,2,4,8)$, $\tau_{\text{harm}} = 1/20$, $\mathcal{N}^+(i)=\emptyset$.

1. **Running, no dependencies**: $C=100, D=80, r=0, w=2$. `STOP(force=True)`: $W^{(0)}=2400$, $W^{(1)}=0$, $c_{\text{true}}=[1,1] \implies \text{CERTIFIED\_HARMFUL}$.
2. **Stopped with nonzero demand**: `stopped`, $C=100, D=80$. `STOP(force=True)`: $E_{\text{upper}}=0 \implies \text{ZERO\_BASELINE\_EXPOSURE}$.
3. **Zero demand and zero capacity**: $C=0, D=0 \implies E_{\text{upper}}=0 \implies \text{ZERO\_BASELINE\_EXPOSURE}$.
4. **Two-service chain ($0 \to 1$)**: $C_0=C_1=100, D_0=D_1=100, s_{01}=1, w=1$. `STOP(force=True)` on $1$: $W^{(0)}=6000, W^{(1)}=0 \implies c_{\text{true}}=[1,1] \implies \text{CERTIFIED\_HARMFUL}$.
5. **Long chain ($0 \to 1 \to 2 \to 3$)**: $C_i=100, D_i=100, s_{i,i+1}=0.5, w=1$. `STOP(force=True)` on $3$: $a^*=(0.875, 0.75, 0.5, 0.0)$, unweighted loss $= 5625$ work units, exposure $= 12000$, $c_{\text{true}} = [0.46875, 0.46875] \implies \text{CERTIFIED\_HARMFUL}$.
6. **Disconnected components**: $\{0\}$ ($w=2, C=D=100$) and $\{1\}$ ($w=1, C=D=100$). `STOP(force=True)` on $1$: loss $3000$, exposure $9000 \implies c_{\text{true}}=[1/3, 1/3] \implies \text{CERTIFIED\_HARMFUL}$.
7. **Partial sensitivity**: $0 \to 1, s_{01}=0.25, C=D=100, w=1$. `STOP(force=True)` on $1$: $a_0^*=0.75$, loss $3750/6000 = 0.625 \implies \text{CERTIFIED\_HARMFUL}$.
8. **Mixed-availability two-node cycle (Corrected C02)**: $0 \leftrightarrow 1, b=(0.5, 1.0), s_{01}=s_{10}=1$. Equations $a_0 = 0.5 a_1, a_1 = a_0 \implies$ **exact unique equilibrium $(0, 0)$** (`(0.5, 0.5)` is NOT a fixed point). However, one-step contraction bound $\overline{L}_{\text{SCC}} = 1$ and $F(\mathbf{b}) = (0.5, 0.5) \ne \mathbf{b}$, so the **finite solver uniformly returns `UNRESOLVED_NUMERICAL`**.
9. **Near-unit cyclic sensitivity (Corrected C02)**: Solver-only fixture $0 \leftrightarrow 1, b=(1,1), s_{01}=s_{10}=0.9999$. At trial point $(0.5, 0.5)$, residual $\|F(\mathbf{a})-\mathbf{a}\|_\infty = 5 \times 10^{-5}$ while true error from $(1,1)$ is $0.5$ (proving residual misuse). From $\mathbf{b}=(1,1)$, $F(\mathbf{b})=\mathbf{b}$ exactly, so exact-GFP-at-$\mathbf{b}$ certifies $(1,1)$ immediately.
10. **Multiple fixed points (Corrected C02)**: $0 \leftrightarrow 1, b=(1,1), s_{01}=s_{10}=1$. Every $(c,c) \in [0,1]^2$ is a fixed point; descending iteration from $\mathbf{b}=(1,1)$ satisfies $F(\mathbf{b})=\mathbf{b}$ exactly, certifying GFP $(1,1)$.
11. **Simultaneous recovery & shock (Corrected C02)**: `stopped`, $C=100, D=100, \tau_{\text{start}}=5, \xi_0(5)=0.5$. `START(timeout=10)`: steps $0..4$ `BOOTING` ($W=0$); step $5$ recovery precedes shock $\xi_0(5)=0.5 \implies C_{\text{eff}}(5)=50 \implies W(5)=50$; steps $6..29$ $W=100$ (baseline exposure $=0 \implies \text{ZERO\_BASELINE\_EXPOSURE}$).
12. **Beneficial update**: `UPDATE_CONFIGURATION(capacity_factor=1.25)` on `running` $C=100, D=125$: $W^{(0)}=3000, W^{(1)}=3750$, gross loss $= 0$, signed net $-750$, $c_{\text{true}}=[0,0] \implies \text{CERTIFIED\_NON\_HARMFUL}$.
13. **Zero baseline exposure**: All `stopped` or $D_i=0 \implies E_{\text{upper}}=0 \implies \text{ZERO\_BASELINE\_EXPOSURE}$.
14. **Target-only loss**: Target $0$ with no consumers $\mathcal{N}^-(0)=\emptyset$: `non_target_loss = 0`, `target_loss > 0`.
15. **Non-target cascading loss (solver-only $s=1, D_1=0$)**: $0 \to 1$, $D_1=0, C_1=100, D_0=100, C_0=100, s_{01}=1$. `STOP(force=True)` on $1$: `target_loss = 0`, `non_target_loss = 3000`, `definitely_affected_ids = ("res-0000",)`.
16. **Harm threshold equality**: 20 equal services ($C=D=100, w=1$). `STOP(force=True)` on one: $c_{\text{true}} = 3000/60000 = 1/20$ exact $\implies \text{CERTIFIED\_HARMFUL}$.
17. **Threshold-straddling enclosure**: Enclosure $[0.0499, 0.0501]$ crosses $1/20 \implies \text{UNRESOLVED\_NUMERICAL}$.
18. **Six Worked Action Trajectories (Replacing placeholder)**:
    - **18a `START_SERVICE`**: `stopped`, $C=100, D=80, \tau_{\text{start}}=5$. With `timeout=30`: $W^{(1)}=2000$ ($t=5..29$), $W^{(0)}=0 \implies \text{ZERO\_BASELINE\_EXPOSURE}$. With `timeout=1`: fails cleanly, $W^{(1)}=0$.
    - **18b `STOP_SERVICE`**: `running`, $C=100, D=80, \tau_{\text{drain}}=5$, `force=False, drain_timeout_s=30`: drains $t=0..4$ ($W^{(1)}=400$) vs $W^{(0)}=2400$, loss $2000 \implies \text{CERTIFIED\_HARMFUL}$.
    - **18c `RESTART_SERVICE` (1-replica)**: $m=1, C=100, D=80, \tau_{\text{start}}=5$: 5-step outage $t=0..4 \implies$ loss $400$, $W^{(0)}=2400$, $c_{\text{true}}=1/6 \implies \text{CERTIFIED\_HARMFUL}$.
    - **18d `RESTART_SERVICE` (2-replica rolling)**: $m=2, c_{\text{nom}}=50, D=100, \tau_{\text{start}}=5$, both `USABLE`: $t=0..4$ replica 0 boots ($S=50$), $t=5..9$ replica 0 recovers and replica 1 boots ($S=50$), $t=10..29$ ($S=100$); loss $= 2 \cdot 5 \cdot 50 = 500$, $c_{\text{true}}=500/3000=1/6 \implies \text{CERTIFIED\_HARMFUL}$.
    - **18e `SCALE_SERVICE`**: $m_{\text{orig}}=1, C=100, D=125, \tau_{\text{prov}}=5$, `target_replicas=2`: $t=0..4$ $S=100$, $t=5..29$ $S=125$; $W^{(0)}=3000, W^{(1)}=3625$ (+625 additional work), gross loss $= 0 \implies \text{CERTIFIED\_NON\_HARMFUL}$.
    - **18f `DELETE_SERVICE`**: Critical node with `confirm_cascade=False` $\implies \text{REFUSED\_POLICY}$ (no intervention trajectory). With `confirm_cascade=True` on $0 \to 1$ ($s_{01}=1, C=D=100$): provider $1$ becomes zero-capacity tombstone, $W^{(0)}=6000, W^{(1)}=0 \implies \text{CERTIFIED\_HARMFUL}$.
19. **Rounding-sensitive threshold comparison**: Rational $1/20$ vs binary64 `0.05` (`0.05000000000000000277555756... > 1/20`); exact cross-multiplication classifies $3000/60000 = 1/20$ as `CERTIFIED_HARMFUL`, never misclassified by float rounding.
20. **Uncertain SCC inputs**: External provider interval $[0.8, 1.0]$ feeding a cyclic SCC with $L_{\text{SCC}}=0.5$: monotonic endpoint solves produce valid $[c_{\text{lower}}, c_{\text{upper}}]$.
21. **Exposure interval containing zero**: $E_{\text{lower}} = 0 < E_{\text{upper}} \implies \text{UNRESOLVED\_DENOMINATOR}$.
22. **Solver budget exhaustion**: Synthetic cyclic graph exceeding $W_{\max} = 50{,}000$ evaluations $\implies \text{UNRESOLVED\_NUMERICAL}$.
23. **Conditional degraded mask**: `degraded, m=2` with rejection sampling ensures $\sum q_{i,k} < 2$, independent of $\delta_i$ given `state`.
24. **Scale-up capacity bound**: $C=100, m_{\text{orig}}=1 \to$ `target_replicas=2`, `capacity_factor=1.25` $\implies C_{\text{eff}} = 250.0 > C$.
25. **Invalid & unsupported payloads**: `state=unknown` or `config_key="unknown_key"` $\implies \text{UNSUPPORTED\_INPUT}$; unchecked `model_construct()` $\implies \text{INVALID\_INPUT}$.
