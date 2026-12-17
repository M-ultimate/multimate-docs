# ADR 0001 — One language per process, contracts in between

Status: accepted, 2026-12-16

## Context

M-Ultimate needs a memory-safe server and agent, mature network libraries (SNMP, SSH, gNMI),
a data/ML ecosystem for later analytics, a stable binary interface for native extensions and
eBPF probes, and a browser console.

## Decision

| Language | Owns |
|---|---|
| Rust | `server/`, `agent/`, shared crates, WASM plugin host |
| Go | `collector/`, `cli/` |
| Python | `sdk/python/`, lab simulators, analytics (later) |
| C | `contracts/include/multimate_plugin.h`, native plugins, eBPF probes (v0.2) |
| TypeScript | console (M4), TypeScript SDK |

Rules:

1. Types come only from `contracts/`; generated code is never edited by hand.
2. Processes talk over gRPC (mTLS) or REST; plugins over WIT or the C ABI.
3. No component imports another language's source.
4. A sixth language needs a new ADR showing none of the five fits.

## Consequences

Four toolchains in CI and more onboarding effort. Mitigated by the same `make check` entry point in every repository, `buf` for
breaking-change detection, and keeping Python and C to their narrow roles.
