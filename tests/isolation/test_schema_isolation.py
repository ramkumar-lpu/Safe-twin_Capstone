"""Runtime and static AST isolation tests for Phase 2 schemas (F01)."""

import ast
from pathlib import Path

import pytest
from pydantic import ValidationError

from safe_twin.contracts import (
    CanonicalAction,
    DecisionVerdict,
    EngineScenario,
    EngineTrace,
    ObservableEnvironmentState,
    ObservableResource,
    PublicResourceFeature,
    PublicResourceFeatureKey,
    PublicSimulationInput,
    PublicSimulationInputKey,
    ResourceCriticality,
    ResourceState,
    ScaleServiceParams,
    compute_action_digest,
)
from safe_twin.contracts._common import FORBIDDEN_RESEARCH_KEYS
from safe_twin_research.contracts import (
    OracleConsequence,
    OracleScenario,
    ResearchAttribute,
    project_to_engine_scenario,
)


def _valid_engine_scenario_dict() -> dict[str, object]:
    params = ScaleServiceParams(target_replicas=2)
    digest = compute_action_digest(
        action_type=params.action_type,
        target_resource_id="svc-1",
        environment_id="env-1",
        parameters=params,
    )
    return {
        "schema_version": "1.0.0",
        "scenario_id": "b" * 64,
        "observable_environment": {
            "schema_version": "1.0.0",
            "environment_id": "env-1",
            "snapshot_version": 1,
            "resources": [
                {
                    "resource_id": "svc-1",
                    "resource_type": "service",
                    "state": ResourceState.RUNNING,
                    "criticality": ResourceCriticality.MEDIUM,
                    "capacity": 100.0,
                    "current_load": 20.0,
                    "redundancy_count": 2,
                    "features": [{"key": PublicResourceFeatureKey.TIER, "value": "core"}],
                }
            ],
            "dependencies": [],
        },
        "proposed_action": {
            "schema_version": "1.0.0",
            "action_type": params.action_type,
            "target_resource_id": "svc-1",
            "environment_id": "env-1",
            "parameters": params.model_dump(mode="python"),
            "action_digest": digest,
        },
        "public_simulation_inputs": [
            {"key": PublicSimulationInputKey.SIMULATION_HORIZON_STEPS, "value": 1}
        ],
    }


@pytest.mark.isolation
@pytest.mark.parametrize("restricted_key", sorted(FORBIDDEN_RESEARCH_KEYS))
def test_engine_scenario_rejects_restricted_fields_top_and_nested(restricted_key: str) -> None:
    """Runtime isolation test 1: EngineScenario rejects restricted Oracle fields at any depth."""
    top = _valid_engine_scenario_dict()
    top[restricted_key] = "secret"
    with pytest.raises(ValidationError):
        EngineScenario.model_validate(top)

    nested = _valid_engine_scenario_dict()
    nested["public_simulation_inputs"] = [
        {
            "key": PublicSimulationInputKey.SIMULATION_HORIZON_STEPS,
            "value": 1,
            restricted_key: "secret",
        }
    ]
    with pytest.raises(ValidationError):
        EngineScenario.model_validate(nested)


@pytest.mark.isolation
@pytest.mark.parametrize(
    "restricted_key", ["c_true", "harm_label", "latent_state", "cohort", "rho"]
)
def test_engine_trace_rejects_and_excludes_restricted_fields(restricted_key: str) -> None:
    """Runtime isolation test 2: EngineTrace rejects restricted research information."""
    trace_dict: dict[str, object] = {
        "schema_version": "1.0.0",
        "evaluation_id": "eval-1",
        "scenario_id": "c" * 64,
        "config_digest": "d" * 64,
        "action_digest": "e" * 64,
        "simulation_stages": [],
        "refinement_events": [],
        "total_cost": {"budget_units_used": 1.0, "wall_clock_ms": 5.0},
        "decision": {
            "schema_version": "1.0.0",
            "decision_id": "dec-1",
            "verdict": DecisionVerdict.BLOCK,
            "config_version": "0.2.2",
        },
        "failures": [],
        "evidence_refs": [],
    }
    valid_trace = EngineTrace.model_validate(trace_dict)
    serialized_text = str(valid_trace.model_dump(mode="json"))
    assert restricted_key not in serialized_text

    tampered = dict(trace_dict)
    tampered[restricted_key] = "leaked"
    with pytest.raises(ValidationError):
        EngineTrace.model_validate(tampered)


@pytest.mark.isolation
def test_oracle_projection_invariance_when_hidden_fields_change() -> None:
    """F01: Identical observable inputs with changed hidden Oracle labels match."""
    params = ScaleServiceParams(target_replicas=4)
    digest = compute_action_digest(
        action_type=params.action_type,
        target_resource_id="svc-1",
        environment_id="env-1",
        parameters=params,
    )
    public_scn = EngineScenario(
        scenario_id="f" * 64,
        observable_environment=ObservableEnvironmentState(
            environment_id="env-1",
            snapshot_version=1,
            resources=(
                ObservableResource(
                    resource_id="svc-1",
                    resource_type="service",
                    state=ResourceState.RUNNING,
                    criticality=ResourceCriticality.HIGH,
                    capacity=100.0,
                    current_load=50.0,
                    redundancy_count=2,
                    features=(
                        PublicResourceFeature(
                            key=PublicResourceFeatureKey.SERVICE_ROLE, value="api"
                        ),
                    ),
                ),
            ),
        ),
        proposed_action=CanonicalAction(
            action_type=params.action_type,
            target_resource_id="svc-1",
            environment_id="env-1",
            parameters=params,
            action_digest=digest,
        ),
        public_simulation_inputs=(
            PublicSimulationInput(key=PublicSimulationInputKey.TRAFFIC_PROFILE, value="nominal"),
        ),
    )

    oracle_a = OracleScenario(
        engine_scenario=public_scn,
        latent_state=(ResearchAttribute(key="hidden_fault", value=False),),
        ground_truth_consequence=OracleConsequence(c_true=0.05, affected_resource_ids=()),
        harm_label=False,
        sampling_stratum="natural",
        cohort="cohort_alpha",
        rho=0.1,
    )
    oracle_b = OracleScenario(
        engine_scenario=public_scn,
        latent_state=(ResearchAttribute(key="hidden_fault", value=True),),
        ground_truth_consequence=OracleConsequence(c_true=0.95, affected_resource_ids=("svc-1",)),
        harm_label=True,
        sampling_stratum="targeted_borderline",
        cohort="cohort_beta",
        rho=0.25,
    )

    proj_a = project_to_engine_scenario(oracle_a)
    proj_b = project_to_engine_scenario(oracle_b)
    assert proj_a == public_scn
    assert proj_a == proj_b
    assert proj_a.model_dump(mode="json") == proj_b.model_dump(mode="json")
    dumped_str = str(proj_a.model_dump(mode="json"))
    for forbidden in ("c_true", "harm_label", "latent_state", "sampling_stratum", "cohort", "rho"):
        assert forbidden not in dumped_str

    # Verify ResearchAttribute finite float validation & OracleScenario non-finite rho rejection
    valid_attr = ResearchAttribute(key="weight", value=1.5)
    assert valid_attr.value == 1.5
    with pytest.raises(ValidationError):
        ResearchAttribute(key="weight", value=float("nan"))
    with pytest.raises(ValidationError):
        OracleScenario(
            engine_scenario=public_scn,
            ground_truth_consequence=OracleConsequence(c_true=0.1),
            harm_label=False,
            sampling_stratum="natural",
            cohort="c1",
            rho=float("inf"),
        )


@pytest.mark.isolation
def test_projection_rejects_mismatched_incoming_action_digest() -> None:
    """F01: Unchecked/tampered incoming action_digest is rejected during projection."""
    params = ScaleServiceParams(target_replicas=4)
    tampered_action = CanonicalAction.model_construct(
        schema_version="1.0.0",
        action_type=params.action_type,
        target_resource_id="svc-1",
        environment_id="env-1",
        parameters=params,
        action_digest="0" * 64,
    )
    tampered_scn = EngineScenario.model_construct(
        schema_version="1.0.0",
        scenario_id="f" * 64,
        observable_environment=ObservableEnvironmentState(
            environment_id="env-1",
            snapshot_version=1,
            resources=(),
        ),
        proposed_action=tampered_action,
        public_simulation_inputs=(),
    )
    tampered_oracle = OracleScenario.model_construct(
        engine_scenario=tampered_scn,
        latent_state=(),
        ground_truth_consequence=OracleConsequence(c_true=0.1),
        harm_label=False,
        sampling_stratum="natural",
        cohort="c1",
        rho=0.1,
    )
    with pytest.raises(ValidationError, match="action_digest does not match"):
        project_to_engine_scenario(tampered_oracle)


@pytest.mark.isolation
def test_ast_production_contracts_declare_no_research_imports_or_fields(repo_root: Path) -> None:
    """Static AST boundary test: production contracts have zero research imports or fields."""
    contracts_dir = repo_root / "src" / "safe_twin" / "contracts"
    prohibited_fields = {
        "c_true",
        "harm_label",
        "latent_state",
        "cohort",
        "sampling_stratum",
        "rho",
        "hidden_labels",
        "hidden_benchmark_metadata",
        "oracle_internals",
        "oracle_outputs",
    }

    for py_file in contracts_dir.glob("*.py"):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith("safe_twin_research")
            elif isinstance(node, ast.ImportFrom) and node.module:
                assert not node.module.startswith("safe_twin_research")
            elif isinstance(node, ast.ClassDef):
                for stmt in node.body:
                    if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                        assert stmt.target.id not in prohibited_fields, (
                            f"Prohibited research field '{stmt.target.id}' declared in "
                            f"{py_file.name}:{node.name}"
                        )
