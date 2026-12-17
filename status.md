# Status — v0.1 skeleton

Last update: 2026-12-16. Milestones refer to [spec-v0.1.md](spec/spec-v0.1.md). Repository layout: [ADR 0003](adr/0003-multi-repositories.md).

## Works and is tested

| Area | Evidence |
|---|---|
| Contracts | `multimate-contracts/tools/check_contracts.py`: OpenAPI 3.1, manifest JSON Schema, error codes, capabilities, C header. All protos compile. |
| Audit hash chain | `multimate-core/crates/multimate-audit`: 6 unit tests (tamper, re-hash, delete, reorder). PostgreSQL trigger refuses UPDATE/DELETE/TRUNCATE. |
| Internal CA | `multimate-core/crates/multimate-pki`: CN forced to the server-assigned id, PEM round-trip, bad CSR refused. |
| Enrollment | One-time token (hash stored), CA fingerprint pinning in the agent, token reuse refused, all audited (`multimate-deployment/lab/e2e.sh`). |
| mTLS agent channel | Heartbeat, inventory, interfaces, metrics stored (`multimate-deployment/lab/e2e.sh`). |
| Revocation | Revoked agent refused on its next call and stops (< 35 s in the lab). |
| REST | health, login/logout, assets, asset detail, agents, revoke, enrollment tokens, topology, audit search/verify. |
| RBAC | Seven roles seeded; every route checks a permission; wildcard only for `owner`. |
| CLI (Go) | login, asset list/inspect, agent list/revoke, enroll-token create, topology, audit search/verify; `MU-CAP-001` for unavailable modules. |
| Python SDK | 11 tests: schema errors, native ⇒ risk 5, sign/verify, tampered manifest or entrypoint, attacker re-signing, path escape. |
| C ABI | Example native plugin loaded by `dlopen` host test; wrong ABI refused. |
| Syslog parser (Go) | RFC 3164 + 5424, year roll-over, peer filtering: 6 tests. |

## Written but not yet compiled

- `multimate-collector`: `internal/snmp` and `cmd/multimate-collector`: need `gosnmp`, `grpc-go` and the
  generated Go stubs (`make gen-go` in multimate-contracts). CI builds them.
- The server does not implement `CollectorService` yet (milestone M2).

## Not started (by milestone)

- **M2**: CollectorService on the server, LLDP → `asset_relation`, config backup store and diff, alert rules.
- **M3**: TOTP, site-scoped roles, action catalog + approval + signed commands to agents, root/intermediate CA split, CA key encryption, idempotency keys, WASM plugin host.
- **M4**: console (React).
- **M5**: packaging, JSON export/import, load test.
