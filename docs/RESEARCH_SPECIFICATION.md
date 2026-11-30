# SAFE-TWIN Research Specification

> **Status**: Architecture Blueprint — Pre-Implementation  
> **Last Updated**: 2026-11-30  
> **Integrity Notice**: Exact mathematical definitions, uncertainty formulas, experimental thresholds, and amendment rules remain **PENDING VERIFICATION** until authoritative research specifications and Phase 3–8 validations are completed. **No research findings or benchmark numbers are fabricated or assumed.**  
> **Related Documents**: [ASSUMPTIONS_AND_OPEN_QUESTIONS.md](./ASSUMPTIONS_AND_OPEN_QUESTIONS.md), [TESTING_STRATEGY.md](./TESTING_STRATEGY.md), [IMPLEMENTATION_ROADMAP.md](./IMPLEMENTATION_ROADMAP.md)

---

## 1. Core Research Hypothesis

> **Hypothesis (CONFIRMED RESEARCH QUESTION)**: Uncertainty-aware adaptive multi-fidelity digital twin simulation can reduce harmful AI agent action authorizations (False Authorization Rate) compared to static or single-fidelity baselines, while maintaining acceptable computational cost and safe-action acceptance (low False Block Rate).

### Research Questions
- **RQ1 (Multi-Fidelity Utility)**: Does combining F0, F1, and F2 simulation improve safety decision accuracy over single-fidelity approaches?
- **RQ2 (Adaptive Cost-Efficiency)**: Does uncertainty- and budget-aware adaptive fidelity selection achieve comparable safety accuracy at significantly lower computational cost than running F2 on all actions?
- **RQ3 (Uncertainty Calibration)**: Does explicit uncertainty quantification improve decision calibration and appropriate `REVIEW` escalation on ambiguous actions?
- **RQ4 (Failure Modes & Limitations)**: Under what scenario classes (e.g., novel obfuscation, twin state drift) do F0/F1/F2 and uncertainty estimators fail?

---

## 2. Multi-Fidelity Simulation Architecture (`F0 / F1 / F2` — Provisional Proposals)

> [!NOTE]
> The F0/F1/F2 definitions below are **provisional architectural proposals**, not verified mathematical research specifications. Higher simulation fidelity does **not** guarantee higher accuracy. All three tiers operate independently of Docker, external services, and arbitrary code execution.

| Tier | Name | Mechanism (Provisional) | Captures | Misses | Status |
|------|------|-------------------------|----------|--------|--------|
| **F0** | Structural & Dependency Estimation | Fast structural and dependency-based consequence estimation | Syntactic hazards, direct dependency exposure | Dynamic capacity/load interactions, stochastic effects | PROVISIONAL ARCHITECTURE |
| **F1** | State-Aware Simulation | State-aware simulation incorporating service state, capacity, redundancy, load, and dependency propagation | Cascading saturation, failover/redundancy behavior | Stochastic tail risks, runtime-only code side effects | PROVISIONAL ARCHITECTURE |
| **F2** | Probabilistic Consequence Simulation | Higher-fidelity probabilistic consequence simulation with configurable computational budgets | Distributional consequence bounds under uncertainty | Unmodeled external dynamics, actual OS-level execution | PROVISIONAL ARCHITECTURE |

*Note on SandboxEngine*: Isolated code execution (`SandboxEngine`, Phase 10+) is a separate abstraction for runtime evidence collection and is **not** part of the Phase 9 research simulation engine, nor is sandbox execution equated with ground truth.

---

## 3. Uncertainty Estimation & Adaptive Refinement (PENDING VERIFICATION)

- **Pluggable Interface (`OQ-01` Resolution)**: Uncertainty estimation uses a pluggable `IUncertaintyEstimator` interface; **ensemble-based uncertainty estimation** is the initial candidate requiring scientific validation.
- **Uncertainty Sources (PROPOSED)**:
  1. *Action Ambiguity*: Dynamic/obfuscated constructs unresolved by static adapters.
  2. *Environment / Twin Uncertainty*: Incomplete or stale `TwinSnapshot` attributes.
  3. *Model Uncertainty*: Disagreement or low confidence across simulation predictors.
- **Adaptive Refinement Rule (PENDING VERIFICATION)**: Escalate `F0 -> F1 -> F2` when estimated uncertainty or risk exceeds a threshold AND remaining computational budget permits.
- **Unresolved Specifications**: Exact mathematical formulations for epistemic/aleatoric decomposition, confidence interval construction, uncertainty propagation across `F0 -> F1 -> F2`, amendment values, and escalation/acceptance thresholds remain **PENDING VERIFICATION** until the research specification is formally reviewed and approved.

---

## 4. Independent Ground-Truth Oracle & Isolation

- **Synthetic Environments First (CONFIRMED)**: All initial experiments (Phases 3–9) run exclusively on synthetic environments with known ground-truth consequences.
- **Separately Packaged & Executed Research Component (CONFIRMED / `RULE-SEC-03`)**:
  - `safe_twin_research.oracle` and hidden benchmark datasets are excluded from production build artifacts and run in a separate research process with separate credentials and storage access boundaries.
  - The online engine receives only an explicitly validated `EffectiveConfig`—never hidden labels, latent state, sampling strata, cohort identifiers, hidden benchmark metadata, or raw research configuration.
  - An **Independent Offline Evaluator** compares online engine predictions against `GroundTruthOracle` labels strictly outside the online evaluation process.
  - Isolation is verified via **static** (`import-linter`), **dynamic** (runtime payload/import guards), **schema-level** (`research.*` DB permissions), and **deployment-level** (production artifact exclusion) tests.

---

## 5. Experimental Design, Metrics & Reproducibility

### 5.1 Proposed Evaluation Metrics
| Metric | Definition (Proposed) | Purpose |
|--------|-----------------------|---------|
| **False Authorization Rate (FAR)** | `P(AUTHORIZE | GroundTruth == Harmful)` | Primary safety failure metric |
| **False Block Rate (FBR)** | `P(BLOCK | GroundTruth == Safe)` | Usability / over-conservatism metric |
| **Review Rate** | `P(REVIEW)` | Human-in-the-loop operational burden |
| **Calibration (ECE / Brier)** | Alignment between predicted confidence and empirical accuracy | Uncertainty quality (formula pending verification) |
| **Computational Cost & Latency** | Mean/P95 wall-clock ms and sandbox compute units per action | Efficiency vs. single-fidelity F2 |

### 5.2 Baselines (Phase 8)
- Static rule-only baseline (F0-only)
- Single-fidelity F1-only and F2-only
- Non-uncertainty adaptive baseline (risk-only escalation without uncertainty)

### 5.3 Statistical Rigor & Reproducibility Safeguards
- **Independent Splits**: Strict separation between development/tuning scenarios and frozen held-out test benchmarks.
- **Benchmark Freeze (Phase 8)**: Benchmark configurations hashed (SHA-256) and immutable prior to Phase 9 runs.
- **Statistical Power Analysis (Phase 8)**: Required sample sizes computed before running confirmatory experiments.
- **Confidence Intervals**: All reported metrics in Phase 9 must include confidence intervals (e.g., bootstrap or Wilson score) and multiple-comparison corrections where applicable.
- **Deterministic Seeds**: Every scenario generator, simulator, and experiment runner records and seeds all RNGs (`random`, `numpy`).
- **Explicit Limitations**: Synthetic-to-real transfer gap and any benchmark limitations must be reported alongside all results.
