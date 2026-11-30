# SAFE-TWIN Deployment Architecture

> **Status**: Architecture Blueprint — Pre-Implementation  
> **Last Updated**: 2026-11-30  
> **Related Documents**: [SANDBOX_ARCHITECTURE.md](./SANDBOX_ARCHITECTURE.md), [SCALABILITY_STRATEGY.md](./SCALABILITY_STRATEGY.md), [TESTING_STRATEGY.md](./TESTING_STRATEGY.md)

---

## 1. Local Development Environment (Target Host)

Designed for the confirmed development workstation: **Windows 11 host, Intel Core i5-12450H (8c/12t), 16 GB RAM, Python 3.11.9, Node.js 22.19.0, WSL2 (Kali Linux), Docker Desktop**.

```mermaid
flowchart TB
    subgraph Win["Windows Host + WSL2 (Kali Linux)"]
        Py["Python 3.11.9 venv (FastAPI + Core Engine + Research)"]
        UI["Node 22 / React Dev Server (Phase 12+)"]
        subgraph DD["Docker Desktop (docker-compose)"]
            PG["PostgreSQL 15+"]
            RD["Redis 7+"]
            SB["Ephemeral SandboxEngine (Phase 10+, bounded)"]
        end
    end
    Py --> PG
    Py --> RD
    Py -->|"Docker API (hardened)"| SB
    UI --> Py
```

- **Resource Discipline**: On 16 GB RAM, local Docker Compose caps PostgreSQL/Redis memory and limits concurrent F2 sandboxes to 2–4 containers.
- **Runtime Verification**: Docker Desktop + `cgroups` + `--network=none` capabilities must be verified prior to Phase 10.

---

## 2. CI/CD Pipeline (GitHub Actions — Phase 0+)

```mermaid
flowchart LR
    PR["Pull Request"] --> Lint["Ruff Lint & Format"]
    Lint --> Type["Mypy --strict"]
    Type --> Import["import-linter (Oracle & Plane Boundaries)"]
    Import --> Sec["Secret Scan & pip-audit"]
    Sec --> Unit["Pytest + Hypothesis (Unit & Isolation)"]
    Unit -->|"Merge to main"| Int["Integration Tests (PG + Redis)"]
    Int --> Build["Build Container Images (Signed)"]
```

- **No Auto-Deploy Without Approval (`RULE-SEC-06`)**: CI builds and verifies artifacts; any push to external registries or cloud deployment requires explicit human approval.

---

## 3. Future Cloud Reference Architecture (PROPOSED — Phase 14/16)

- **Compute**: AWS ECS or EKS (Kubernetes) (proposed deployment target) running stateless API pods and separate simulation/sandbox worker node groups (`SandboxEngine` isolated on dedicated nodes with **Firecracker** as preferred isolation candidate or **gVisor** as alternative, subject to compatibility, security, and cost evaluation).
- **Build Artifact Exclusion**: Production container images and deployment artifacts MUST exclude `safe_twin_research` (`safe_twin_research.oracle`) and all hidden benchmark datasets.
- **Data**: Amazon RDS for PostgreSQL (Multi-AZ, encrypted at rest, RLS enabled) + Amazon ElastiCache for Redis + S3 (WORM/Object Lock for archived audit logs).
- **Infrastructure as Code**: Terraform for cloud provisioning; Helm/Kubernetes manifests for workloads.
- **Secrets & Networking**: AWS Secrets Manager / HashiCorp Vault; private subnets for DB/Redis/Workers; strict egress-deny security groups on F2 sandbox nodes.
- **Observability**: Structured JSON logs (`structlog`), Prometheus metrics, Grafana dashboards, OpenTelemetry tracing.
- **Disaster Recovery (Proposed)**: Automated RDS backups + WAL archiving (target RPO < 5 min, RTO < 30 min).
