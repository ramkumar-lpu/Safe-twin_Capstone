# SAFE-TWIN Sandbox Architecture

> **Status**: Architecture Blueprint — Pre-Implementation  
> **Last Updated**: 2026-11-30  
> **Critical Rule**: Untrusted code MUST NEVER execute on the host OS (`RULE-SEC-04`). Docker alone is NOT a sufficient security boundary for hostile code.  
> **Related Documents**: [THREAT_MODEL.md](./THREAT_MODEL.md), [HIGH_LEVEL_DESIGN.md](./HIGH_LEVEL_DESIGN.md), [DEPLOYMENT_ARCHITECTURE.md](./DEPLOYMENT_ARCHITECTURE.md)

---

## 1. Purpose & Threat Context

`SandboxEngine` (Phase 10+) is a **dedicated abstraction for isolated code execution and runtime evidence collection**, strictly decoupled from the F0/F1/F2 simulation pipeline. Future sandbox evidence may supplement the simulation pipeline through a typed evidence aggregation interface (`ISandboxEvidenceAggregator`), but **sandbox execution is never equated with ground truth** and is not required for Phase 9 research simulations. Because evaluated payloads may be malicious, obfuscated, or destructive (e.g., `rm -rf`, fork bombs, container-escape attempts, credential exfiltration), the sandbox must enforce **defense-in-depth** isolation.

---

## 2. Defense-in-Depth Isolation Layers

```mermaid
flowchart TB
    Untrusted["Untrusted Agent Action (SandboxEngine Payload, Phase 10+)"]
    L1["Layer 1: Static Pre-Screen & Resource Limits (CPU, RAM, PIDs, Timeout)"]
    L2["Layer 2: Hardened Container (Non-root, Read-only rootfs, Cap-Drop ALL, Seccomp, AppArmor, No Net)"]
    L3["Layer 3: VM / Kernel Boundary (Firecracker microVM preferred; gVisor alternative — PROPOSED PRODUCTION)"]
    Fixture["Ephemeral Twin Fixture (tmpfs overlay, synthetic data only)"]

    Untrusted --> L1 --> L2 --> L3 --> Fixture
```

| Layer | Mechanism | Environment Scope | Notes |
|-------|-----------|-------------------|-------|
| **Layer 1: Process & Resource** | `cgroups v2` CPU/memory caps, `pids_limit`, `RLIMIT_*`, hard `SIGKILL` wall-clock timeout | Dev & Prod | Prevents fork bombs and DoS |
| **Layer 2: Container Hardening** | `--network=none`, `--read-only`, `--cap-drop=ALL`, `--security-opt=no-new-privileges`, custom `seccomp` + `AppArmor`, non-root UID | Dev (Docker) & Prod | **Necessary but NOT sufficient alone** for hostile code |
| **Layer 3: VM / Syscall Isolation** | **Firecracker** microVMs (preferred candidate) or **gVisor** (`runsc`, alternative) | Proposed Production (Phase 10+/16) | Final selection requires compatibility, security, and cost evaluation; must be independently validated |

---

## 3. Ephemeral Sandbox Lifecycle

```mermaid
sequenceDiagram
    autonumber
    participant Sim as Decision / Evidence Aggregator
    participant Mgr as SandboxEngine Manager
    participant Runtime as Container / microVM Runtime
    participant Mon as Sandbox Monitor

    Sim->>Mgr: Request Isolated Execution (CanonicalAction, TwinFixture, ResourceLimits)
    Mgr->>Runtime: Provision Ephemeral Sandbox (tmpfs, network=none, cap-drop=ALL)
    Runtime-->>Mgr: Sandbox Ready
    Mgr->>Runtime: Mount Read-Only Input + Synthetic Fixture
    Mgr->>Mon: Start Wall-Clock Timer & Syscall/FS Diff Watcher
    Runtime->>Runtime: Execute Action Inside Sandbox
    alt Completes within Timeout
        Mon-->>Mgr: Capture Exit Code, Stdout/Stderr (bounded), FS Diff, Attempted Egress
    else Timeout or Policy Violation
        Mon->>Runtime: Emergency SIGKILL + Force Destroy
        Mon-->>Mgr: Report Timeout / Resource Violation (Fail-Closed)
    end
    Mgr->>Runtime: Destroy Sandbox & Wipe Ephemeral Volume
    Mgr-->>Sim: Return SandboxEvidence (typed runtime evidence, NOT ground truth)
```

---

## 4. Resource Limits & Filesystem Security

- **CPU & Memory**: Configurable per-evaluation quotas (e.g., 0.5–1.0 vCPU, 256–512 MB RAM with `--memory-swap` disabled to prevent swap thrashing).
- **Process Count**: `--pids-limit=64` to neutralize fork bombs.
- **Network**: `--network=none` by default. No DNS, no metadata service (`169.254.169.254`), no loopback bridging to host services.
- **Filesystem**: Read-only root filesystem; writable scratch space strictly on size-bounded `tmpfs` (`--tmpfs /tmp:rw,noexec,nosuid,size=64m`). **Zero host bind mounts** (`-v /host:/container` is strictly forbidden for untrusted workloads).
- **Output Bounds**: `stdout`/`stderr` truncated at configurable byte limits (e.g., 64 KB) to prevent log-flooding DoS.

---

## 5. Development Environment Verification (Windows / WSL2 / Docker Desktop)

Before implementing Phase 10 sandbox workers on the local development machine (Windows host, 16 GB RAM, WSL2 Kali Linux, Docker Desktop), the following checks must pass:
1. Verify Docker daemon accessibility inside WSL2 (`docker info`).
2. Verify `cgroups v2` memory/PID limit enforcement in Docker Desktop.
3. Verify `--network=none`, `--read-only`, `--cap-drop=ALL`, and `--security-opt=no-new-privileges` operate without error.
4. Benchmark container startup/teardown overhead on 16 GB RAM to calibrate local F2 concurrency limits (recommended: max 2–4 concurrent F2 sandboxes locally).

---

## 6. Sandbox Configuration Contract (Proposed)

```python
class ResourceLimits(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    cpu_cores: float = Field(gt=0.0, le=2.0, default=0.5)
    memory_mb: int = Field(ge=64, le=2048, default=256)
    tmpfs_mb: int = Field(ge=16, le=512, default=64)
    pids_limit: int = Field(ge=8, le=256, default=64)
    timeout_seconds: float = Field(gt=0.5, le=60.0, default=15.0)
    network_enabled: bool = False  # Default-deny
```
