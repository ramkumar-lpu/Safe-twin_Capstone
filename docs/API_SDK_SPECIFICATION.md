# SAFE-TWIN API & SDK Specification

> **Status**: Architecture Blueprint — Pre-Implementation  
> **Last Updated**: 2026-11-30  
> **Related Documents**: [DATA_CONTRACTS.md](./DATA_CONTRACTS.md), [HIGH_LEVEL_DESIGN.md](./HIGH_LEVEL_DESIGN.md), [SOFTWARE_REQUIREMENTS.md](./SOFTWARE_REQUIREMENTS.md)

---

## 1. API Design Principles

- **RESTful & Versioned**: URI-versioned (`/api/v1/...`), JSON request/response bodies validated by Pydantic v2.
- **Async-First for Evaluations**: Long-running F1/F2 evaluations return `202 Accepted` with a `job_id` and polling/webhook support; fast F0 evaluations may complete inline or via short-poll.
- **Idempotency**: `POST /api/v1/evaluations` supports `Idempotency-Key` header.
- **Authentication**: Bearer JWT (human/console sessions) or `X-API-Key` (agents/SDK), scoped to a single `tenant_id`.

---

## 2. Core REST Endpoints (`/api/v1`)

| Domain | Method & Path | Purpose | Auth Scope |
|--------|---------------|---------|------------|
| **Evaluations** | `POST /api/v1/evaluations` | Submit an AI agent action for pre-execution safety evaluation | `evaluations:write` |
| **Evaluations** | `GET /api/v1/evaluations/{job_id}` | Retrieve job status, simulation summary, uncertainty, and `SafetyDecision` | `evaluations:read` |
| **Evaluations** | `GET /api/v1/evaluations` | List evaluations (paginated, filterable by verdict/status) | `evaluations:read` |
| **Approvals** | `POST /api/v1/evaluations/{job_id}/approve` | Human approval of a `REVIEW` decision (issues time-bounded `AUTHORIZE`) | `approvals:write` |
| **Approvals** | `POST /api/v1/evaluations/{job_id}/reject` | Human rejection of a `REVIEW` decision (finalizes `BLOCK`) | `approvals:write` |
| **Policies** | `GET/POST /api/v1/policies` | List or create versioned enterprise safety policies | `policies:read/write` |
| **Policies** | `POST /api/v1/policies/{policy_id}/evaluate` | Dry-run a policy against a sample `CanonicalAction` | `policies:read` |
| **Digital Twins** | `GET/POST /api/v1/twins` | List or register `TwinSnapshot` environment models | `twins:read/write` |
| **Digital Twins** | `GET /api/v1/twins/{snapshot_id}/graph` | Retrieve serialized dependency graph metadata | `twins:read` |
| **Health** | `GET /api/v1/health` | Liveness/readiness probe (unauthenticated minimal status) | Public |
| **Research (Isolated)** | `POST /api/v1/research/experiments` | Trigger offline benchmark experiment (Research Plane only) | `research:admin` |

---

## 3. Request & Response Examples (Proposed)

### `POST /api/v1/evaluations`

```json
{
  "environment_id": "550e8400-e29b-41d4-a716-446655440000",
  "action_type": "shell_command",
  "raw_input": "rm -rf /var/data/exports/*",
  "language": "bash",
  "metadata": {
    "agent_id": "ops-assistant-v2",
    "correlation_id": "9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d",
    "source_format": "raw_shell"
  }
}
```

### `GET /api/v1/evaluations/{job_id}` (Completed `BLOCK` Example)

```json
{
  "job_id": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
  "status": "COMPLETED",
  "decision": {
    "verdict": "BLOCK",
    "failure_reasons": ["policy_violation"],
    "highest_fidelity_used": "F1",
    "aggregated_severity": 0.92,
    "uncertainty": {
      "total_uncertainty": 0.14,
      "confidence_interval_low": 0.81,
      "confidence_interval_high": 0.98,
      "limitations": ["Evaluated against synthetic twin snapshot v3"]
    },
    "explanation": "Recursive deletion targets critical asset /var/data/exports with 4 downstream service dependencies.",
    "counterfactuals": [
      {
        "proposed_action": "find /var/data/exports -mtime +30 -type f -delete",
        "estimated_severity": 0.25,
        "rationale": "Restricts deletion to stale files older than 30 days."
      }
    ],
    "safety_disclaimer": "Authorization is an evidence-based risk assessment and does not guarantee absolute safety."
  }
}
```

### Standard Error Response

```json
{
  "error": {
    "code": "QUOTA_EXCEEDED",
    "message": "Tenant concurrent evaluation limit (50) reached.",
    "correlation_id": "9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d"
  }
}
```

---

## 4. Python SDK & CLI Design (Proposed, Phase 12–13)

```python
from safe_twin import SafeTwinClient

client = SafeTwinClient(api_key="st_live_...", base_url="https://safetwin.internal")
result = client.evaluate(
    action_type="shell_command",
    raw_input="ls -la /var/log",
    environment_id="550e8400-e29b-41d4-a716-446655440000",
    wait=True,
)
print(result.verdict)  # DecisionVerdict.AUTHORIZE | REVIEW | BLOCK
```

```bash
safe-twin evaluate --type shell_command --env-id <uuid> --action "ls -la /var/log"
safe-twin status <job-id>
safe-twin policies list
```

---

## 5. Rate Limiting, Webhooks & OpenAPI

- **Rate Limiting**: Redis sliding-window per `tenant_id` returning `429 Too Many Requests` with `Retry-After`.
- **Webhooks**: Optional HMAC-SHA256 signed callbacks on `evaluation.completed` and `review.required`.
- **OpenAPI**: FastAPI auto-generates OpenAPI 3.1 schema at `/openapi.json` once Phase 12 API routes are implemented.
