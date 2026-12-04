# Phase 3C-M2 independent numerical audit

**PHASE_3C_M2_REQUIRES_CORRECTION**

A valid graph produces two proved-one enclosures that exclude the exact equilibrium. Correct the shortcut and its regressions before requesting M3 authorization. M1 acceptance stands.

## Numerical findings

1. **High — unsound shortcut across SCCs.** In `research/src/safe_twin_research/oracle/equilibrium.py:335`, the §5.2 shortcut checks membership in the entire graph. Use four resources with base values A=B=P=1, Q=0. Edges A→B and B→A have sensitivity 1/2. A→P and P→Q have sensitivity 1. The provider-first solution has Q=P=0, hence A=min((1+B)/2,P)=0 and B=(1+A)/2=1/2. The kernel finalized P as [0, 2^-1074], then returned A=B=[1,1], both flagged exact, after four charged rows. It inspected P's base instead of P's solved enclosure. Test current-component membership first, require finalized exact-one evidence for every positive-sensitivity provider outside that component, and retain the complete charged shortcut sweep. Add this graph and an equivalent external-provider fixture.
2. **Medium — minimum loses exact-one evidence.** In `research/src/safe_twin_research/oracle/arithmetic.py:183`, min(lift(1),lift(2)) produced [1,1] with both flags false. Section 5.1 explicitly permits the singleton-one result of exact endpoint selection as proof. Here the proved-one operand is necessarily selected. Implement the specified minimum rule and test both argument orders. Its numeric endpoints were correct.
3. **Medium — exported display helper leaks untyped arithmetic failures.** At `arithmetic.py:277`, compute_display_consequence(0.,1.,1.,inf) raised `OverflowError: cannot convert Infinity to integer ratio`. Inputs (0.,1.,1.,0.) raised `ZeroDivisionError: Fraction(0, 0)`. Section 5 requires typed numerical failure and §5.3 requires valid ordered positive exposure before division. Apply finite, order and domain validation at this public helper before Fraction conversion, and test it directly. The higher-level evaluate_exact_decision checks those inputs.

## Integrity and scope

HEAD `10d99f6d47a902a766d9fb8fe1850be8c602f9a8`. Recomputed raw member digests and aggregate bindings:

| Artifact | SHA-256 |
|---|---|
| Accepted M1 snapshot, 139 paths | aeec364bf5a01cda8db7c51a9b813a165029d54fa609d47e429a431c404f5e63 |
| M1 controlling audit | 343631fd4d2b71f0f975037f17830780926188785eeb5e0f178fc4531933bb01 |
| M1 acceptance decision | 46933ea63b841d60d6554386b84e18c3d6aa9c3ef8e0219308be62398c8d82ad |
| M2 authorization | 41f07e6b592714f24a26de938493402d7ed1e939e86beb059f57fc09add50a01 |
| M2 full candidate, repository and reconciliation workspace, 145 paths | 5aa5f7b948f5f6deeb89e7ccc9eb9d47341086bc0c0b9ccd71c638e7b6a8af22 |
| M2 subset, 143 paths, excludes original and M2 implementation authorizations | 77f012207fb123b3fdb5cc5ba6828f3fef8c74d1ee580d36ec7a8b5ca2f46b6a |
| Frozen provisional, 141 paths, including retained R1 adversarial test | 7c15b24f0fec1a8fc1f4e8b4883a346f79c5cdf88805d23e930048b6d64cf9f8 |
| Submitted adversarial test, repository and retained copy | 3d81902bbb24b67eeb7dba5b7030483add45a0bfefbd0a0092ecced7b15c9ca3 |
| Reconciliation report | 1e84be04a59c55f1d87f012c7bd0fd6b201932e859454eba54ef01bb0a14e449 |
| Approved v0.8 specification | 6c95aec4d3f6d3ff90f8ecc02aeb352b8c82a49435f324efdce41dcef4d4226a |

All M1 manifest members retained. Only docs/PROGRESS.md differed from the accepted M1 bytes. Six additions comprised two governance documents, arithmetic.py, equilibrium.py, and their two submitted tests. Both modules and the provisional test matched their frozen copies. Protected tracked diff against HEAD exited 0 excluding only the pre-existing PROGRESS.md and contracts/oracle_scenario.py changes. Initial inventory 75 (2 modified, 73 untracked). Audit addition brings it to 76 (2 modified, 74 untracked).

## Execution and independent witnesses

Private native ext4 workspace `/home/ram/safetwin-audit/m2.5MzmIiOA`, CPython 3.11.18. Offline frozen sync succeeded. Offline lock check printed `Resolved 41 packages in 2ms`. Focused Ruff printed `All checks passed!` and `4 files already formatted`. Strict mypy printed `Success: no issues found in 2 source files`. Import isolation printed `Contracts: 4 kept, 0 broken.` All succeeded.

The nine submitted M2 tests ran once: `9 passed in 2.09s` (exit 0). **Measurement limitation:** coverage.py inherited the production-only source setting. It measured 0/238 production branches and omitted both research modules. Submitted-test-only M2 coverage is unavailable. The suite was not repeated. A separate auditor probe run explicitly measured research code. Arithmetic covered 66/86 branches (76.74%) and 156/176 statements. Equilibrium covered 101/118 branches (85.59%) and 221/237 statements. Antigravity's combined 89 passes in 21.91s and module counts 83/86 and 112/118 are internal evidence. Accepted M1 results were reused. M6 package and module coverage gates remain open.

- Independent Fraction corner references covered mixed signs, cancellation-capable intervals, subnormal products and positive-denominator division. Checks covered exact zero identities, signed-zero normalization, negative subnormals, extrema, clipping, signed differences, contradictory intersections, overflow and invalid denominators.
- DAG chain and reciprocal SCC enclosed 3/4 and (3/7,5/7) respectively. Resource/edge reversal preserved condensation. Saturated unit cycles returned immediately after two rows. A mixed unit-bound cycle failed with UNIT_BOUND_SCC. An external provider in [0.8,1] propagated wide enclosures through 200 iterations (1202 rows).
- With stored b=0.95 and s=0.9/0.95, the symmetric GFP b(1−s)/(1−bs) equals 1014120480182582347891143854619/2028240960365166769808431893019. The observed [0.4999999999999974,0.5000000003174809] contains it. The L=0 residual lower bound at b exceeds it. For b=1−2^-53 and s=1−2^-20 the exact GFP 9007199254740991/9007199255789567 lay in [0.999999999534338,0.9999999999999999]. Both consumed 1202 rows. By inspection the cyclic sweeps use old vectors synchronously, evaluate residuals at the new lower trial, select opposite sensitivity endpoints, and use upward internal slope bounds and a downward positive 1−L denominator. Certified lower bounds increase and upper bounds decrease. The shortcut defect bypasses this entire procedure.
- Instrumented actual evaluations across 50,000 singleton solves with one tracker. Counts matched at 49,999 and 50,000. Attempt 50,001 failed before evaluation and preserved the last identity (baseline,49999,0,0,dag,a). Cap 10 on the reciprocal graph charged two shortcut and eight point rows. Row 11 was refused with last identity (fixture,0,0,2,upper,b). No optional row cache was present.
- Zero and uncertain exposures classified separately. The clipped display enclosed exact quotients even with minimum positive subnormal exposure. Singleton zero/one evidence, exact width 1/10000 and its next wider case behaved as required. Fraction(0.05) exceeds 1/20. Exactly representable 3000/60000 certified harmful at equality. The float immediately below 0.05 certified non-harmful at unit exposure. Narrow and wide straddles returned their respective precedence reasons. Directed sums of 30 and 600 work terms of 100 reproduced the Fixture 16 threshold straddle at helper level. Full trajectory and world certification belong to later milestones.

The audit changed only this report. Production execution remains disabled.
