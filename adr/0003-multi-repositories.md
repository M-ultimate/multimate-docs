# ADR 0003 — Fourteen repositories in the M-ultimate organisation

Status: accepted, 2026-12-17. Supersedes [ADR 0002](0002-two-repositories.md).

## Decision

| Repository | Visibility | Content | Depends on |
|---|---|---|---|
| `multimate-contracts` | public | Protobuf, OpenAPI, JSON Schema, WIT, C ABI, error codes, capabilities; Rust crate and Go stubs | — |
| `multimate-core` | public | `multimate-server`, crates `multimate-pki`, `multimate-audit` | contracts |
| `multimate-agent` | public | Linux agent | contracts, core (`multimate-pki`) |
| `multimate-collector` | public | SNMPv3 / Syslog / LLDP collector | contracts |
| `multimate-console` | public | Web console (M4) | contracts (OpenAPI) |
| `multimate-cli` | public | `multimate` command line | contracts (OpenAPI) |
| `multimate-plugin-sdk` | public | Plugin tooling (Python now, Rust and TS later) | contracts |
| `multimate-plugins-community` | public | Community plugins and examples | contracts, plugin-sdk |
| `multimate-docs` | public | Specification, ADRs, diagrams, status | — |
| `multimate-deployment` | public | Compose, systemd, lab and end-to-end test | images and binaries of the above |
| `multimate-enterprise` | private | Enterprise modules, internal vision documents | public repos |
| `multimate-enterprise-connectors` | private | Certified proprietary connectors | contracts, plugin-sdk |
| `multimate-security-services` | private | Advanced SIEM/SOAR, PAM, HSM/KMS | contracts, core |
| `multimate-release` | private | Assembly, signing, SBOM, channels, compatibility matrix | everything |

The collector is a 14th repository added to the 13 of the original plan: it is a separate Go
process with its own release cycle.

## Rules

1. **Private depends on public; public never depends on private.**
2. Cross-repository dependencies are git dependencies on `branch = "main"` during v0.1
   development, and on **tags** from the first release. `multimate-release` keeps the
   compatibility matrix.
3. A contract change lands in `multimate-contracts` first, is tagged, then consumers bump.
4. All public repositories share the same CLA, PR template, SECURITY and CONTRIBUTING files.

## Consequences

Contract changes need a release of `multimate-contracts` before consumers can use them, and
end-to-end tests live in `multimate-deployment`, which checks out the other repositories.
