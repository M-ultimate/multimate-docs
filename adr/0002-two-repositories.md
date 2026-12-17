# ADR 0002 — Private monorepo, public export

Status: superseded by [ADR 0003](0003-multi-repositories.md) on 2026-12-17

## Context

The target organisation lists thirteen repositories (core, contracts, agent, console, CLI, SDK,
community plugins, docs, deployment, and four private ones). For one maintainer at v0.1, thirteen
repositories mean thirteen CIs, cross-repo version bumps for every contract change, and
boundaries frozen before they are understood.

## Decision

- `multimate-private` (private): the whole tree, including `enterprise/`, `connectors-certified/`
  and `release/`.
- `multimate` (public): exported from the private repo by `tools/public_core.py` with an
  allowlist, a denylist, a secret scan and a check that no public file references enterprise code.
- A directory becomes its own repository when its API is stable and it has its own contributors.

## Consequences

Public contributions land on the public repo and are brought back into the private one by
cherry-pick. The CI `boundary` job keeps the public tree free of private references.
