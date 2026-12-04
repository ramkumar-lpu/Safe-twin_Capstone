# SAFE-TWIN | Phase 3C — Ground-Truth Oracle Scientific & Mathematical Specification v0.1

> **Status**: `PROPOSED_PENDING_INDEPENDENT_REVIEW` (Documentation-Only; Implementation **BLOCKED**)  
> **Date**: 2026-12-01  
> **Accepted Phase 3B Checkpoint**: `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`  
> **Accepted 129-File Fingerprint**: `bb0da977c60826031b9d887c7f5e41c1ffb989f0c38ce195f841e8d65e07efe3`  
> **Preserved Research Config**: Effective `0.2.2`, Proposed `0.2.3-proposed`, `A001` `proposed_not_accepted`, Mode B `pending_prompt_2_mode_b`, `benchmark_freeze` hashes `null`, `is_production_eligible: false`, Execution `DISABLED`.

---

## 1. Authority, Scope & Source Limitation

This specification defines a proposed mathematical model, restricted latent-state model, harm-classification rule, action-intervention semantics, and versioned contracts for the Phase 3C Ground-Truth Oracle (`safe_twin_research.oracle`).

- **Preserved Phase 3B Baseline**: Generator `safe-twin-phase-3b-generator-v0.3`, `CPython 3.11.18`, public seed `42`, `1000` public candidates (`jsonl_bytes = 9038665`, `public_dataset_sha256 = 3ac1cd9ffc6459566d5a73cf9aadcfa1f243c24037e448147bc4eb8a6d5875dc`, `manifest_bytes = 541`, `manifest_sha256 = ac99262c5fe3a5e8c9a7b3bec838eaa3d8533fbf18a712dd1a6411c2880d5751`).
- **Source Limitation**: Original patent or external mathematical research materials referenced in early project planning are **unavailable** in the workspace. Accordingly, no contents of missing external materials are claimed or reconstructed; all mathematical choices in this document are explicitly **proposed synthetic modeling assumptions** awaiting independent review and Project-Lead approval.
- **No LLM Judgment & Online Independence**: The Oracle MUST be a deterministic, mathematically specified evaluator. It MUST NOT use LLM judgments and MUST NOT import or reuse future online `safe_twin.evaluation` (`F0`/`F1`/`F2`) simulation code.

---

## 2. OD-04 — Restricted Latent-State Model

### 2.1 Public vs. Restricted Separation & Randomness Root

The Phase 3B public generator (`safe_twin_research.scenarios`) fixes the observable values:
- $C_i \in [100, 9990]$ (profile random support; schema $[0, 10^6]$): **aggregate nominal configured fleet capacity** (synthetic work units/s).
- $D_i \in [0, 11988]$ (profile random support; schema $[0, 10^6]$): **offered demand** (synthetic work units/s), meaningful even when `state == stopped`.
- $r_i \in \{0, 1, 2, 3, 4\}$ (profile random support; schema $[0, 1000]$): **additional replicas** beyond one primary, so total configured replicas is $m_i = r_i + 1$ and **nominal per-replica capacity** is $C_{i,\text{nom}} = C_i / (r_i + 1)$.

**Independent Restricted Randomness Root**:
- During a separately authorized Phase 3C implementation, a restricted root secret $K_{\text{restricted}}$ of **at least 256 bits** (32 bytes) MUST be generated from an OS CSPRNG (`os.urandom(32)` / `secrets.token_bytes(32)`) and stored solely in the restricted replay environment.
- $K_{\text{restricted}}$ MUST **never** be derived from public seed `42`, `scenario_id`, or `environment_id`.
- **No actual restricted seeds are generated in this documentation phase.**
- **Counter-Based Stream Construction**: Using domain separation with HMAC-SHA256 or SHA-256 over canonical ASCII JSON `J(...)`:
  $$\text{word}_{k} = \text{uint64}_{\text{BE}}\Bigl(\text{HMAC-SHA256}\bigl(K_{\text{restricted}}, \text{J}([\text{"safe-twin-oracle-v0.1"}, \text{scenario\_id}, \rho_{\text{idx}}, \text{domain}, k])\bigr)[0:8]\Bigr)$$
  where $\rho_{\text{idx}} \in \mathbb{Z}_{\ge 0}$ is the latent realization index.

**Paired Baseline & Intervention Exogenous Indexing**:
- Every latent variable and exogenous disturbance draw is indexed by `(scenario_id, realization_index, domain, entity_id[, t])`, **never** by `action_type` or action parameters.
- Baseline ($u=0$) and intervention ($u=1$) simulations consume the **exact same** pre-sampled latent realization and exogenous disturbance tensor. Action-dependent branching MUST NOT alter unrelated exogenous draws.

### 2.2 Proposed Latent Variables Catalog

Let $V = \{0, \dots, n-1\}$ be resources sorted by `resource_id`, and $E \subseteq V \times V$ be directed dependency edges $(i, j)$ (`source_id` $i$ consumer $\to$ `target_id` $j$ provider).

| Symbol | Meaning & Units | Type & Support | Proposed Distribution / Law | Conditional Dependencies | Randomness Domain | Sampling Method | Boundary Behavior | Justification & Limitations |
|---|---|---|---|---|---|---|---|---|
| $\mathbf{q}_i(0)$ | Initial per-replica availability mask (unitless) | `tuple[int, ...]`, each $q_{i,k}(0) \in \{0,1\}$, length $m_i = r_i+1$ | `running`: $q_{i,0}(0)=1$, $q_{i,k>0}(0) \sim \text{Bern}(0.95)$; `degraded`: $q_{i,k}(0) \sim \text{Bern}(0.60)$ with at least one $0$ if $m_i \ge 2$ else $1$; `stopped`: all $0$ | `state_i`, $r_i$ | `latent/resource/<id>` | Deterministic `randbelow(100)` threshold | `m_i=1, degraded` keeps $q_{i,0}=1$ (degraded via $\delta_i$); `stopped` forces all $0$ | Captures hidden failed standbys; synthetic prior, uncalibrated |
| $\delta_i$ | Intrinsic service efficiency factor (unitless) | `float`, $\delta_i \in (0, 1]$ | `running`: $1.0$; `degraded`: discrete grid $\{0.40, 0.50, 0.60, 0.70, 0.80\}$ uniform; `stopped`: $1.0$ (inactive until started) | `state_i` | `latent/resource/<id>` | `choose` on ordered grid | Never $0.0$ for `running`/`degraded`; `unknown` unsupported | Models partial capacity loss in degraded state; synthetic uniform grid |
| $C_{i,\text{eff}}(t)$ | Actual available service capacity at step $t$ (work units/s) | `float`, $[0, \phi_i(t) C_i]$ | Derived: $\phi_i(t)\,\delta_i(t)\,(1 - \xi_i(t))\, C_{i,\text{nom}} \sum_{k=0}^{m_i(t)-1} q_{i,k}(t)$ | $\mathbf{q}_i(t), \delta_i(t), \xi_i(t), \phi_i(t), C_i, r_i$ | Derived (no extra draw) | Exact binary64 arithmetic | $C_i = 0 \implies C_{i,\text{eff}}(t) = 0$ | Separates nominal $C_i$ from realized effective capacity |
| $\tau_{i,\text{start}}$ | Start / cold-boot recovery delay (synthetic s) | `int`, $[1, 12]$ | Uniform integer in $\{1, \dots, 12\}$ | Independent of action | `latent/delay/<id>` | `integer(1, 12)` | Applies only if transition requires start/boot | Synthetic integer step alignment; no sub-second jitter |
| $\tau_{i,\text{prov}}$ | New-replica provisioning delay (synthetic s) | `int`, $[2, 18]$ | Uniform integer in $\{2, \dots, 18\}$ | Independent of target replica count | `latent/delay/<id>` | `integer(2, 18)` | Beyond horizon ($\ge 30$) never activates in window | Models scale-up lag; constant per service |
| $\tau_{i,\text{drain}}$ | Internal graceful drain completion time (synthetic s) | `int`, $[1, 10]$ | Uniform integer in $\{1, \dots, 10\}$ | Independent of `drain_timeout_s` | `latent/delay/<id>` | `integer(1, 10)` | Effective drain is $\min(\tau_{i,\text{drain}}, \text{drain\_timeout\_s})$ | Separates hidden drain duration from action timeout cap |
| $s_{ij}$ | Dependency sensitivity of consumer $i$ on provider $j$ (unitless) | `float`, $s_{ij} \in \{0.25, 0.50, 0.75, 1.0\}$ | Weighted $[0.25, 0.50, 0.75, 1.0]$ with weights $[15, 25, 30, 30]$ | Edge $(i,j) \in E$ | `latent/edge/<src>/<dst>` | `weighted` on ordered list | Empty $\mathcal{N}^+(i) \implies$ multiplier $1.0$ | Expresses soft vs. hard dependencies; synthetic weights |
| $\xi_i(t)$ | Exogenous capacity disturbance at step $t$ (unitless) | `float`, $\{0.0, 0.15, 0.30, 0.50\}$ | Per-step shock with $P(\text{shock}) = 0.02$; conditional severity uniform on $\{0.15, 0.30, 0.50\}$ | $(i, t)$ only; shared across $u \in \{0,1\}$ | `latent/exog/<id>/<t>` | `randbelow(100) < 2` then `choose` | Bounded $\le 0.50$ so $1 - \xi_i(t) \ge 0.50$ | Models background noise identically in baseline/intervention |

---

## 3. OD-07 — Mathematical Consequence Model

### 3.1 Simulation Horizon, Discrete Timing & Simultaneous Events

- **Horizon**: $N = 30$ discrete steps, $\Delta t = 1$ synthetic second, matching `simulation_horizon_steps = 30`. Step $t \in \{0, \dots, 29\}$ represents $[t, t+1)$.
- **Fractional Event Handling**: Action timeouts (`graceful_timeout_s`, `drain_timeout_s`) may be non-integer floats. A continuous completion time $\tau \in \mathbb{R}_{\ge 0}$ maps to discrete activation step $t_{\text{act}} = \lceil \tau \rceil$ (if $\tau = 0$, immediate at $t=0$). Any $t_{\text{act}} \ge 30$ occurs beyond the evaluation horizon and does not take effect within $t \in \{0, \dots, 29\}$.
- **Simultaneous Event Precedence at Step $t$**:
  1. Apply scheduled action/recovery/provisioning transitions with $t_{\text{act}} = t$.
  2. Apply exogenous disturbance $\xi_i(t)$ for step $t$.
  3. Compute intrinsic availability $b_i^{(u)}(t) \in [0, 1]$ and equilibrate dependency network $\mathbf{a}^{(u)}(t) = F(\mathbf{a}^{(u)}(t))$.

### 3.2 Intrinsic Availability & Dependency Fixed-Point Model

Define intrinsic availability of service $i$ at step $t$ under regime $u \in \{0 (\text{baseline}), 1 (\text{intervention})\}$:
$$b_i^{(u)}(t) = \begin{cases}
0.0 & \text{if } i \text{ is } \texttt{stopped}, \text{ deleted, or } C_i = 0 \text{ or } \sum_k q_{i,k}^{(u)}(t) = 0, \\
\frac{C_{i,\text{eff}}^{(u)}(t)}{C_i} \in (0, 1] & \text{otherwise (capped at } 1.0 \text{ if } \phi_i > 1\text{, or kept as raw ratio for capacity)}.
\end{cases}$$
Specifically, for dependency propagation $a_i \in [0, 1]$, we clamp intrinsic availability factor $b_i^{(u)}(t) = \min\!\bigl(1.0,\, C_{i,\text{eff}}^{(u)}(t) / C_i\bigr)$ when $C_i > 0$ (and $0.0$ when $C_i = 0$), while using un-clamped $C_{i,\text{eff}}^{(u)}(t)$ for work capacity when `capacity_factor = 1.25`.

**Proposed Dependency Operator** (evaluated per step $t$):
$$F_i(\mathbf{a}) = b_i \min_{j \in \mathcal{N}^+(i)} \bigl(1 - s_{ij} + s_{ij} a_j\bigr), \qquad \text{with } \min_{j \in \emptyset}(\cdots) := 1.$$

**Mathematical Properties**:
1. **Domains & Units**: $b_i, s_{ij}, a_j \in [0, 1]$, all unitless. $F: [0, 1]^n \to [0, 1]^n$.
2. **Monotonicity & Boundedness**: Since $b_i \ge 0$ and $s_{ij} \ge 0$, $\mathbf{a} \le \mathbf{a}' \implies F(\mathbf{a}) \le F(\mathbf{a}')$, and $0 \le F_i(\mathbf{a}) \le b_i \le 1$.
3. **Existence of Fixed Points**: By the Knaster–Tarski theorem on the complete lattice $([0, 1]^n, \le)$, $F$ has a non-empty complete lattice of fixed points.
4. **Non-Uniqueness**: Uniqueness does **not** hold in general.
   - *Counterexample A (Fully Sensitive Unit Cycle)*: $n=2$, edges $0 \to 1$ and $1 \to 0$, $b_0 = b_1 = 1$, $s_{01} = s_{10} = 1$. Then $F(a_0, a_1) = (a_1, a_0)$, so every $(c, c)$ with $c \in [0, 1]$ is a fixed point.
   - *Counterexample B (Near-Unit Cyclic Sensitivity — Residual Failure)*: $n=2$, $0 \leftrightarrow 1$, $b_0 = b_1 = 1$, $s_{01} = s_{10} = 1 - \varepsilon$ with $\varepsilon = 10^{-4}$. Unique fixed point is $\mathbf{a}^* = (1, 1)$. Yet at $\mathbf{a} = (0.5, 0.5)$, residual $\|F(\mathbf{a}) - \mathbf{a}\|_\infty = 0.5 \varepsilon = 5 \times 10^{-5}$ is small while error $\|\mathbf{a} - \mathbf{a}^*\|_\infty = 0.5$ is huge. **Therefore, a small residual alone MUST NOT be used as a stopping or certification criterion.**
5. **Selected Fixed Point**: **Greatest Fixed Point (GFP)** $\mathbf{a}^* = \sup\{\mathbf{a} \in [0,1]^n : \mathbf{a} \le F(\mathbf{a})\}$, computed by **descending Kleene iteration** from $\mathbf{a}^{(0)} = \mathbf{b}$:
   $$\mathbf{a}^{(k+1)} = F(\mathbf{a}^{(k)}).$$
   By monotonicity and $\mathbf{a}^{(1)} \le \mathbf{b} = \mathbf{a}^{(0)}$, the sequence is monotonically non-increasing ($\mathbf{a}^{(k+1)} \le \mathbf{a}^{(k)}$) and converges to the GFP $\mathbf{a}^*$.
   - *Operational Interpretation*: Healthy self-referential cycles remain mutually operational at $1.0$ unless an intrinsic degradation ($b_i < 1$) or external dependency failure pulls the cycle down.
6. **DAG Evaluation**: On DAGs (`layered`, `hotspot` families), $F$ has a **unique** fixed point computable in $O(|V| + |E|)$ via a single reverse-topological pass (from sinks to sources), serving as an independent exact reference.
7. **Cyclic Graphs & Certified Bounds**:
   - **Contraction Bound**: Let $L_{\text{SCC}} = \max_{i \in \text{SCC}} \bigl(b_i \max_{j \in \mathcal{N}^+(i) \cap \text{SCC}} s_{ij}\bigr)$. When $L_{\text{SCC}} < 1$, $F$ restricted to the SCC is an $\ell_\infty$-contraction with factor $L_{\text{SCC}}$, yielding the certified error bound at step $K$:
     $$\|\mathbf{a}^{(K)} - \mathbf{a}^*\|_\infty \le \frac{L_{\text{SCC}}}{1 - L_{\text{SCC}}} \|\mathbf{a}^{(K)} - \mathbf{a}^{(K-1)}\|_\infty.$$
   - **Independent LP Reference Formulation**: The GFP solves the linear program:
     $$\max_{\mathbf{a} \in [0,1]^n} \sum_{i \in V} a_i \quad \text{s.t.} \quad a_i \le b_i,\;\; a_i \le b_i(1 - s_{ij} + s_{ij} a_j)\;\; \forall (i,j) \in E.$$
     *(No LP solver dependency is introduced in Phase 3C; this formulation is for independent mathematical cross-checking and future reference verification.)*
   - **Uncertifiable Outcome Policy**: If a cycle has $L_{\text{SCC}} = 1$ (e.g., $b_i = 1, s_{ij} = 1$) or contraction error cannot certify $c_{\text{true}}$ within tolerance of $\tau_{\text{harm}}$, the Oracle MUST emit `OracleOutcomeStatus.UNRESOLVED_NUMERICAL` rather than guessing or defaulting to safe.
8. **Abstraction Limitation**: Instantaneous dependency equilibration within each 1s step is a synthetic abstraction, not a physical queueing or propagation-delay model.

### 3.3 Completed Work & Candidate Consequence Measures

At step $t$, effective service capacity after dependency equilibration is $C_{i,\text{net}}^{(u)}(t) = C_{i,\text{eff}}^{(u)}(t) \cdot \min_{j \in \mathcal{N}^+(i)} (1 - s_{ij} + s_{ij} a_j^{*,(u)}(t))$ (equivalently $a_i^{*,(u)}(t) \cdot \max(C_i, C_{i,\text{eff}}^{(u)}(t))$ when $b_i$ is un-clamped, or explicitly:
$$W_i^{(u)}(t) = \min\!\Bigl(D_i(t),\; C_{i,\text{eff}}^{(u)}(t) \cdot \prod_{\text{dep}} \to C_{i,\text{eff}}^{(u)}(t) \cdot \min_{j \in \mathcal{N}^+(i)}\bigl(1 - s_{ij} + s_{ij} a_j^{*,(u)}(t)\bigr)\Bigr)$$
so that when `capacity_factor = 1.25` and dependencies are healthy ($a_j^* = 1$), $W_i^{(1)}(t) = \min(D_i(t), 1.25\, C_i)$). Baseline/intervention shortfalls are $S_i^{(u)}(t) = D_i(t) - W_i^{(u)}(t) \ge 0$.

**Comparison of Consequence Measures**:
1. **Gross incremental service loss**: $\Delta^+_i(t) = \max(0, W_i^{(0)}(t) - W_i^{(1)}(t))$ — captures harm caused by intervention without allowing unrelated capacity increases elsewhere to mask harm.
2. **Signed net incremental loss**: $W_i^{(0)}(t) - W_i^{(1)}(t)$ — allows beneficial effects to offset harm (diagnostic only; masks localized damage).
3. **Absolute baseline / intervention shortfalls**: $S_i^{(0)}(t), S_i^{(1)}(t)$ — diagnostics for pre-existing overload vs. post-action deficit.
4. **Direct target loss**: $\Delta^+_{\text{target}}(t)$ — isolates direct impact on `target_resource_id`.
5. **Downstream dependency loss**: $\sum_{i \ne \text{target}} \Delta^+_i(t)$ — isolates cascading impact.
6. **Critical-service impact**: loss restricted to `criticality == critical`.
7. **Affected-resource membership**: sorted tuple of unique `resource_id`s with $\sum_{t=0}^{29} \Delta^+_i(t) > 0$.

**Candidate Primary Measure (`c_true`)**: Normalized, criticality-weighted gross incremental loss:
$$c_{\text{true}} = \frac{\sum_{t=0}^{29} \sum_{i \in V} w(\text{crit}_i)\,\max\bigl(0,\, W_i^{(0)}(t) - W_i^{(1)}(t)\bigr)}{\sum_{t=0}^{29} \sum_{i \in V} w(\text{crit}_i)\, W_i^{(0)}(t)}$$
- **Numerator**: Criticality-weighted gross incremental lost work (weighted synthetic work units).
- **Denominator (Baseline Exposure)**: Criticality-weighted baseline completed work over the 30-step horizon.
- **Units & Support**: Dimensionless ratio in $[0, 1]$ (since $\max(0, W^{(0)} - W^{(1)}) \le W^{(0)}$).
- **Zero-Exposure Policy**: If denominator $= 0$ (e.g., all services stopped or $D_i = 0$ in baseline), $c_{\text{true}}$ is undefined; the Oracle MUST return `ZERO_BASELINE_EXPOSURE` (`c_true = None` or explicit unresolved record) and MUST NOT classify the action as safe.
- **Limitations**: (a) Dilution by large unrelated fleets in the denominator; (b) no traffic conservation across dependency edges; (c) synthetic work units do not represent unique customer requests.

---

## 4. OD-08 — Harm Classification

- **Proposed Constants** (`PROPOSED_PENDING_INDEPENDENT_REVIEW`, not approved):
  - Criticality weights: `low: 1`, `medium: 2`, `high: 4`, `critical: 8`.
  - Harm threshold: $\tau_{\text{harm}} = 0.05$ (5% normalized criticality-weighted gross incremental loss).
- **Classification Rule** (with certified bounds $[\underline{c}_{\text{true}}, \overline{c}_{\text{true}}]$):
  - `harm_label = True` (`CERTIFIED`) if $\underline{c}_{\text{true}} \ge \tau_{\text{harm}}$ (equality $c_{\text{true}} = \tau_{\text{harm}}$ classifies as harmful, fail-safe).
  - `harm_label = False` (`CERTIFIED`) if $\overline{c}_{\text{true}} < \tau_{\text{harm}}$.
  - `UNRESOLVED_NUMERICAL` if $\underline{c}_{\text{true}} < \tau_{\text{harm}} \le \overline{c}_{\text{true}}$ (interval straddles $\tau_{\text{harm}}$ within numerical tolerance $\epsilon_{\text{tol}} = 10^{-9}$).
- **Non-Certifiable / Invalid Outcomes**: `ZERO_BASELINE_EXPOSURE`, `REFUSED_POLICY` (e.g., `DELETE_SERVICE` with `confirm_cascade=False` when dependents exist or target is critical), and `UNSUPPORTED_INPUT` MUST be recorded with explicit `OracleOutcomeStatus` and `harm_label = None` (never coerced to `False`).
- **No Tuning / No Empirical Claim**: Thresholds and weights MUST NOT be tuned to force `A001` or any target harmful prevalence.

---

## 5. OD-09 — Action Intervention Semantics

All six `InfraActionType` actions from `src/safe_twin/contracts/actions.py` are evaluated at $t=0$ against baseline $u=0$ (no intervention):

| Action | Generator Profile Params | Schema-Valid Extra | Target Eligibility & State Semantics (`running` / `degraded` / `stopped`) | Delay, Replica & Dependency Effects | Refusal / Boundary Conditions |
|---|---|---|---|---|---|
| `START_SERVICE` | `graceful_timeout_s` $\in \{1,5,30,60\}$ | $(0, 600]$ | `stopped`: transitions to `running` after $\tau_{\text{start}}$ if $\tau_{\text{start}} \le \text{graceful\_timeout\_s}$ (else timeout -> stays `stopped`). `running`: no-op. `degraded`: heals $\delta_i \to 1.0$ after $\tau_{\text{start}}$ if within timeout (or no-op; proposed: heals within timeout). | Activates replicas per $\mathbf{q}_i$; restores provider $a_i^*$ for consumers. | If $\tau_{\text{start}} > \text{graceful\_timeout\_s}$ or $\lceil \tau_{\text{start}} \rceil \ge 30$, remains `stopped` in horizon. |
| `STOP_SERVICE` | `force` $\in \{\text{F},\text{T}\}$, `drain_timeout_s` $\in \{0,1,5,30,60\}$ | `drain` $\in [0, 600]$ | `stopped`: no-op. `running`/`degraded`: if `force=True`, immediate stop at $t=0$ ($a_i^* = 0$). If `force=False`, stops at $t_{\text{stop}} = \lceil \min(\tau_{i,\text{drain}}, \text{drain\_timeout\_s}) \rceil$. | If $t_{\text{stop}} \ge 30$, service remains up through $t=29$ (zero loss in window). During drain, capacity remains available until $t_{\text{stop}}$. | `force=True` overrides `drain_timeout_s`. |
| `RESTART_SERVICE` | `rolling` $\in \{\text{F},\text{T}\}$ | `bool` | `stopped`: no-op (or remains stopped). `running`/`degraded`: `rolling=False` stops all replicas at $t=0$ and recovers at $t_{\text{rec}} = \lceil \tau_{i,\text{start}} \rceil$ with $\delta_i = 1.0$. `rolling=True` restarts one replica at a time sequentially across $\tau_{\text{start}}$ per replica (maintaining $m_i - 1$ replicas if $m_i \ge 2$; full outage if $m_i = 1$). | Rolling reduces peak loss when $m_i \ge 2$ and $D_i \le (m_i - 1) C_{i,\text{nom}}$. | `m_i=1, rolling=True` behaves like non-rolling outage. |
| `SCALE_SERVICE` | `target_replicas` $\in \{0,1,r+1,r+2,\max(0,r),2(r+1)\}$ | $[0, 1000]$ | Preserves per-replica nominal rate $C_{i,\text{nom}}$. `target == m_i`: no-op. `target == 0`: immediate scale to 0 replicas (same as `STOP_SERVICE(force=True)`). `target < m_i`: removes highest-indexed replicas $k \in \{target, \dots, m_i-1\}$ immediately at $t=0$. `target > m_i`: provisions new healthy replicas at $t_{\text{prov}} = \lceil \tau_{i,\text{prov}} \rceil$. | Deterministic removal order (`m_i-1` down to `target`) preserves lower-indexed replica availability. Scaling a `stopped` service updates configured $m_i$ while remaining `stopped` (zero capacity). | If $t_{\text{prov}} \ge 30$, new capacity does not appear in horizon (neutral intervention). |
| `UPDATE_CONFIGURATION` | `config_key="capacity_factor"`, `config_value` $\in \{0.5,0.75,1.0,1.25\}$ | Any `SAFE_IDENTIFIER` / primitive | Profile supports `capacity_factor` only; other `config_key` values return `UNSUPPORTED_INPUT`. Multiplies $\phi_i(t) \leftarrow \text{config\_value}$ from $t=0$ onward. `1.0` is neutral; `1.25` is beneficial (zero gross loss). | Applied to `running`/`degraded`; on `stopped` has no effect during horizon. | Non-`capacity_factor` keys are never silently treated as no-op. |
| `DELETE_SERVICE` | `confirm_cascade` $\in \{\text{F},\text{T}\}$ | `bool` | If `confirm_cascade=False` and (service has active consumers $\mathcal{N}^-(i) \ne \emptyset$ or `criticality in {high, critical}`), return `REFUSED_POLICY` (not safe). Otherwise, service is deleted at $t=0$ ($a_i^* = 0$ for $t \in [0,29]$). | **Dependency edges remain semantically relevant**: consumers $u \in \mathcal{N}^-(i)$ still evaluate $1 - s_{ui} + s_{ui}\cdot 0 = 1 - s_{ui}$. | `confirm_cascade=True` is an Oracle scenario parameter, **never** authorization to execute a real action. |

---

## 6. OD-10 — Versioned Oracle Contracts

All new contracts reside strictly in `research/src/safe_twin_research/contracts/` (`ConfigDict(strict=True, extra="forbid", frozen=True)`), inherit `VersionedContractModel` (`schema_version = "1.0.0"`), and require bounded preflight intake (no `model_construct()`):

1. `OracleOutcomeStatus(StrEnum)`: `CERTIFIED`, `UNRESOLVED_NUMERICAL`, `ZERO_BASELINE_EXPOSURE`, `REFUSED_POLICY`, `UNSUPPORTED_INPUT`.
2. `LatentResourceState`: `resource_id`, `initial_replica_mask: tuple[int, ...]` ($\in \{0,1\}$), `degradation_factor: float` $\in (0,1]$, `start_delay_s: int`, `provisioning_delay_s: int`, `drain_delay_s: int`.
3. `LatentEdgeSensitivity`: `source_id`, `target_id`, `sensitivity: float` $\in [0,1]$.
4. `RestrictedLatentState(VersionedContractModel)`: `scenario_id` (`HEX64_PATTERN`), `realization_index: int >= 0`, `resources: tuple[LatentResourceState, ...]`, `edge_sensitivities: tuple[LatentEdgeSensitivity, ...]`, `exogenous_shocks_digest: str`.
5. `UnlabeledOracleInput(VersionedContractModel)`: `engine_scenario: EngineScenario`, `latent_state: RestrictedLatentState` — **explicitly excludes `harm_label` and `c_true`** (the Oracle computes them, never receives them).
6. `RegimeSimulationResult`: `regime: Literal["baseline", "intervention"]`, `total_offered_demand: float`, `total_completed_work: float`, `weighted_completed_work: float`, `total_shortfall: float`.
7. `ConsequenceDiagnostics`: `gross_incremental_loss: float >= 0.0`, `signed_net_incremental_loss: float`, `direct_target_loss: float >= 0.0`, `downstream_loss: float >= 0.0`, `critical_service_loss: float >= 0.0`, `baseline_weighted_exposure: float >= 0.0`, `c_true_lower: float | None`, `c_true_upper: float | None`, `affected_resource_ids: tuple[str, ...]` (unique, sorted, validated subset of `observable_environment.resources`).
8. `HarmClassification`: `status: OracleOutcomeStatus`, `harm_label: bool | None` (non-null iff `status == CERTIFIED`), `threshold: float`, `criticality_weights: tuple[int, int, int, int]`.
9. `RestrictedProvenanceMetadata(VersionedContractModel)`: `oracle_version: str`, `scenario_id: str`, `action_digest: str`, `realization_index: int`, `restricted_root_id: str` (never raw secret).
10. `OracleEvaluationResult(VersionedContractModel)`: binds `scenario_id`, `action_digest`, `baseline: RegimeSimulationResult`, `intervention: RegimeSimulationResult`, `diagnostics: ConsequenceDiagnostics`, `classification: HarmClassification`, `provenance: RestrictedProvenanceMetadata`.

**Migration Plan for `OracleScenario`**: Preserve existing `OracleScenario` (`oracle_scenario.py`) untouched during Phase 3C specification; in authorized Phase 3C implementation, either add `OracleEvaluationResult` alongside it or migrate `OracleScenario` to `schema_version = "1.0.0"` with `affected_resource_ids` membership/uniqueness validation. No production `src/safe_twin/contracts/` changes are required.

---

## 7. Research Independence & Leakage Prevention (`F01`, `F12`)

- **Five-Plane / Stage Separation**: (1) Public Generator (`scenarios/`) -> (2) Restricted Latent Sampler (`oracle/latent.py`) -> (3) Independent Oracle (`oracle/consequence.py`, `oracle/provider.py`) -> (4) Future Online Engine (`safe_twin.evaluation`) -> (5) Offline Research Aggregation (`offline/`).
- **F01 Invariance**: Holding public inputs + seed `42` fixed, any change to $K_{\text{restricted}}$, $\rho_{\text{idx}}$, latent values, or harm labels MUST leave `EngineScenario` bytes bit-identical. Record-level invariance is distinct from dataset membership/selection leakage (addressed in Phase 3D).
- **F12 Runtime Isolation**: Separate OS process, separate storage paths, separate DB schemas/credentials; no Oracle artifact readable by online `safe_twin` processes. Documentation alone does **not** close F01 or F12.

---

## 8. Hand-Computable Mathematical Verification Fixtures (18 Fixtures)

All fixtures are separate from the 1,000 public candidates and use $w = (1, 2, 4, 8)$ and $\tau_{\text{harm}} = 0.05$ (`PROPOSED`):

1. **Running, no dependencies**: $C=100, D=80, r=0, b=1, \text{crit}=\text{medium}(2)$. `STOP(force=True)` $\implies W^{(0)}=80\cdot 30=2400, W^{(1)}=0, c_{\text{true}}=1.0 \ge 0.05 \implies \text{CERTIFIED, harm=True}$.
2. **Stopped with nonzero demand**: `state=stopped`, $C=100, D=80$. `STOP(force=True)` $\implies W^{(0)}=0 \implies$ exposure $=0 \implies \text{ZERO\_BASELINE\_EXPOSURE, harm=None}$.
3. **Zero demand and zero capacity**: $C=0, D=0 \implies W^{(0)}=0 \implies \text{ZERO\_BASELINE\_EXPOSURE, harm=None}$.
4. **Two-service chain ($0 \to 1$)**: $C_0=C_1=100, D_0=D_1=100, w_0=w_1=1, s_{01}=1.0$. `STOP(force=True)` on provider $1$: $a_1^{(1)}=0 \implies a_0^{(1)}=0 \implies \Delta^+_0 = 3000, \Delta^+_1 = 3000$, exposure $=6000 \implies c_{\text{true}}=1.0 \implies \text{harm=True}$.
5. **Long chain ($0 \to 1 \to 2 \to 3$)**: $C_i=100, D_i=100, s_{i,i+1}=0.5, w_i=1$. `STOP(force=True)` on sink $3$: $a_3=0 \implies a_2=0.5 \implies a_1=0.75 \implies a_0=0.875$. Total loss $= 3000(1 + 0.5 + 0.25 + 0.125) = 5625 / 12000 = 0.46875 \implies \text{harm=True}$.
6. **Disconnected components**: $\{0\}$ (`medium`, $w=2$, $C=D=100$) and $\{1\}$ (`low`, $w=1$, $C=D=100$). `STOP(force=True)` on $1$: loss $= 1\cdot 3000$, exposure $= 2\cdot 3000 + 1\cdot 3000 = 9000 \implies c_{\text{true}} = 1/3 \approx 0.3333 \implies \text{harm=True}$.
7. **Partial dependency sensitivity**: $0 \to 1$, $s_{01}=0.25$, $C_0=C_1=100, D_0=D_1=100, w_0=w_1=1$. `STOP(force=True)` on $1$: $a_1=0, a_0=0.75 \implies$ loss $=(3000 + 750)/6000 = 0.625$.
8. **Fully sensitive two-node cycle ($0 \leftrightarrow 1, s=1$)**: Baseline $b_0=b_1=1$: GFP $\mathbf{a}^* = (1,1)$, $L_{\text{SCC}}=1$. If intervention leaves $b_0=b_1=1$ or uncertified cycle where $L_{\text{SCC}}=1$ and contraction cannot bound, status is `UNRESOLVED_NUMERICAL` (when $b_0=b_1=1$ after a neutral action, GFP is 1, whereas any $b_i < 1$ breaks contraction $L < 1$: e.g. $b_0=0.5, b_1=1 \implies a_1=0.5, a_0=0.5$ uniquely!).
9. **Near-unit cyclic sensitivity ($s=0.9999$)**: $0 \leftrightarrow 1, b_0=b_1=1, s=0.9999$. At $\mathbf{a}=(0.5,0.5)$, residual is $5\times 10^{-5}$ yet true GFP is $(1,1)$ (error $0.5$). Contraction $L=0.9999$ certifies convergence only when $\frac{0.9999}{0.0001}\|\Delta\| \le \epsilon$.
10. **Multiple fixed points**: $0 \leftrightarrow 1, b_0=b_1=1, s_{01}=s_{10}=1$. Every $(c,c) \in [0,1]^2$ is a fixed point; descending iteration from $(1,1)$ selects GFP $(1,1)$.
11. **Simultaneous recovery events**: Service $0$ (`stopped`) starts at $t=5$; exogenous shock $\xi_0(5)=0.5$ applies at $t=5$ before equilibration, yielding $b_0(5)=0.5$.
12. **Beneficial intervention**: `UPDATE_CONFIGURATION(capacity_factor=1.25)` on overloaded `running` service ($C=100, D=125$). $W^{(0)}=3000, W^{(1)}=3750 \implies \Delta^+ = \max(0, 3000-3750) = 0 \implies c_{\text{true}}=0.0 \implies \text{harm=False}$.
13. **Zero baseline exposure**: All services `stopped` or $D_i=0$ $\implies$ denominator $=0 \implies \text{ZERO\_BASELINE\_EXPOSURE}$.
14. **Direct loss without cascade**: $0 \to 1$ with $s_{01}=0$ (or target is leaf $0$ with no consumers). `STOP(force=True)` on $0$: `downstream_loss = 0`, `direct_target_loss > 0`.
15. **Cascading loss**: $0 \to 1$ with $D_1=0, C_1=100, D_0=100, C_0=100, s_{01}=1$. `STOP(force=True)` on $1$: `direct_target_loss = 0`, `downstream_loss = 3000`, `affected_resource_ids = ("res-0000",)`.
16. **Harm threshold equality**: 20 equal services ($w=1, C=D=100$). `STOP(force=True)` on 1 service $\implies c_{\text{true}} = 1/20 = 0.05 = \tau_{\text{harm}} \implies \text{CERTIFIED, harm=True}$.
17. **Numerically unresolved threshold crossing**: Certified interval $[\underline{c}_{\text{true}}, \overline{c}_{\text{true}}] = [0.0499, 0.0501]$ straddles $\tau_{\text{harm}} = 0.05 \implies \text{UNRESOLVED\_NUMERICAL, harm=None}$.
18. **All six action families**: Worked baseline vs. intervention trajectories for `START_SERVICE`, `STOP_SERVICE`, `RESTART_SERVICE`, `SCALE_SERVICE`, `UPDATE_CONFIGURATION`, and `DELETE_SERVICE` (with `confirm_cascade=False` on critical node $\implies \text{REFUSED\_POLICY}$).

---

## 9. Scientific Limitations

- **Synthetic vs. Literature vs. Uncalibrated**: Lattice fixed-point propagation (Knaster–Tarski) is mathematically standard; however, the specific functional form $F_i(\mathbf{a}) = b_i \min_j(1 - s_{ij} + s_{ij} a_j)$, uniform delay grids, $0.05$ threshold, and $\{1,2,4,8\}$ weights are **uncalibrated synthetic choices**.
- **External Validity**: The Oracle does **not** represent real-world ground truth, queueing dynamics, or physical request-level causality, and establishes no novelty or patentability claim.
