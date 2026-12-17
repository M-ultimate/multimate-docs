<div align="center">

<img src=".github/assets/banner.svg" alt="M-Ultimate Eye of God — DOCS" width="100%">

<img alt="status v0.1-dev" src="https://img.shields.io/badge/status-v0.1--dev-00ff9c?style=for-the-badge&labelColor=0a0e14"> <img alt="licence Apache--2.0" src="https://img.shields.io/badge/licence-Apache--2.0-5fafff?style=for-the-badge&labelColor=0a0e14"> <img alt="lang Markdown" src="https://img.shields.io/badge/lang-Markdown-30363d?style=for-the-badge&labelColor=0a0e14&logo=markdown&logoColor=white"> <img alt="lang draw.io" src="https://img.shields.io/badge/lang-draw.io-30363d?style=for-the-badge&labelColor=0a0e14"> <a href="https://github.com/M-ultimate/multimate-docs/actions"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/M-ultimate/multimate-docs/ci.yml?branch=main&style=for-the-badge&labelColor=0a0e14&label=ci"></a>

**`multimate-docs`** · Specification, decisions, diagrams

</div>

---

```console
┌──(root㉿eog)-[~/multimate-docs]
└─# cat status.md
[+] M1 enrollment + mTLS + revocation + audit: done
[~] M2 collector service, config backup: next
[ ] M3 TOTP, approved actions, WASM host
[ ] M4 console
[ ] M5 release v0.1
```

## ⟦ about ⟧

The written reference of M-Ultimate Eye of God: what v0.1 is, why it is built this way, and how far it got.

## ⟦ features ⟧

| | |
|---|---|
| **`Spec`** | `spec/spec-v0.1.md`: scope, languages, data model, contracts, security, acceptance |
| **`Status`** | `status.md`: what works, what is next |
| **`ADR`** | Languages, repository layout |
| **`Diagrams`** | draw.io SVG: components, data model, enrollment, plugin lifecycle |

## ⟦ install ⟧

```bash
git clone https://github.com/M-ultimate/multimate-docs
```

## ⟦ usage ⟧

**[+]** Regenerate diagrams

```bash
python3 tools/diagrams.py
```

**[+]** Regenerate every README of the organisation

```bash
python3 tools/readme_kit.py ..
```

## ⟦ layout ⟧

```text
spec/   status.md   adr/   architecture/   tools/
```

> [!NOTE]
> Diagrams open in diagrams.net for editing.

## ⟦ ecosystem ⟧

| repo | role | |
|---|---|---|
| 🟢 [`multimate-contracts`](https://github.com/M-ultimate/multimate-contracts) | Single source of truth for every interface |  |
| 🟢 [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Control plane: PKI, mTLS, RBAC, hash-chained audit |  |
| 🟢 [`multimate-agent`](https://github.com/M-ultimate/multimate-agent) | Zero-shell Linux agent over mutual TLS |  |
| 🟢 [`multimate-collector`](https://github.com/M-ultimate/multimate-collector) | Agentless SNMPv3, Syslog and LLDP collection |  |
| 🟢 [`multimate-console`](https://github.com/M-ultimate/multimate-console) | Web command center |  |
| 🟢 [`multimate-cli`](https://github.com/M-ultimate/multimate-cli) | Command line for operators |  |
| 🟢 [`multimate-plugin-sdk`](https://github.com/M-ultimate/multimate-plugin-sdk) | Build, sign and verify plugins |  |
| 🟢 [`multimate-plugins-community`](https://github.com/M-ultimate/multimate-plugins-community) | Community plugins and examples |  |
| 🟢 [`multimate-docs`](https://github.com/M-ultimate/multimate-docs) | Specification, decisions, diagrams |  ◀ you are here |
| 🟢 [`multimate-deployment`](https://github.com/M-ultimate/multimate-deployment) | Install, lab and end-to-end test |  |

## ⟦ responsible use ⟧

> [!WARNING]
> M-Ultimate Eye of God is a **governance and administration platform for infrastructure you own or are explicitly authorised to manage**. Discovery only targets declared ranges, every action is authenticated, approved and recorded in a hash-chained audit log. Using it against systems without authorisation is illegal and outside the scope of this project.

## ⟦ contribute ⟧

```text
[1] read CONTRIBUTING.md        [2] make check must pass
[3] sign the CLA (bot asks)    [4] security issues → SECURITY.md, never public issues
```

<div align="center">

<sub><code>M-ULTIMATE // EYE OF GOD</code> · Apache-2.0 · <a href="https://github.com/M-ultimate">github.com/M-ultimate</a></sub>

</div>
