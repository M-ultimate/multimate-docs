<div align="center">

<img src=".github/assets/banner.svg" alt="M-Ultimate Eye of God — DOCS" width="100%">

<img alt="status: v0.1-dev" src="https://img.shields.io/badge/status-v0.1--dev-00ff9c?style=for-the-badge&labelColor=0a0e14"> <img alt="licence: Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-5fafff?style=for-the-badge&labelColor=0a0e14"> <img alt="lang: Markdown" src="https://img.shields.io/badge/lang-Markdown-30363d?style=for-the-badge&labelColor=0a0e14&logo=markdown&logoColor=white"> <img alt="lang: draw.io" src="https://img.shields.io/badge/lang-draw.io-30363d?style=for-the-badge&labelColor=0a0e14"> <a href="https://github.com/M-ultimate/multimate-docs/actions"><img alt="ci" src="https://img.shields.io/github/actions/workflow/status/M-ultimate/multimate-docs/ci.yml?branch=main&style=for-the-badge&labelColor=0a0e14&label=ci"></a>

</div>

# multimate-docs

multimate-docs is the written reference of M-Ultimate Eye of God: the v0.1 specification, the architecture decision records, the draw.io diagrams, the status of every milestone, and the generators of the diagrams and of every README of the organisation.

- [Homepage](https://github.com/M-ultimate) | [Source Code Repository](https://github.com/M-ultimate/multimate-docs) | [Documentation](https://github.com/M-ultimate/multimate-docs) | [Issues](https://github.com/M-ultimate/multimate-docs/issues) | [Edit this page](https://github.com/M-ultimate/multimate-docs/blob/main/tools/readme_kit.py)

## Packages & Binaries

- [multimate-docs](#multimate-docs)
  - [diagrams.py](#diagramspy)
  - [readme_kit.py](#readme_kitpy)

---

## multimate-docs

Specification, ADRs, diagrams, status, README and diagram generators. `SOURCE`

**Installed size:** `220 KB`  
**How to install:**

```bash
git clone https://github.com/M-ultimate/multimate-docs
```

<details>
<summary><b>Dependencies:</b></summary>

- python3
- python3-pyfiglet (README banners)
- diagrams.net (to edit the .drawio.svg files)

</details>

### diagrams.py

Regenerates architecture/*.drawio.svg.

```console
root@kali:~# python3 tools/diagrams.py
```

### readme_kit.py

Regenerates the README and banner of every repository from tools/help/.

```console
root@kali:~# python3 tools/readme_kit.py ..
```

---

## Ecosystem

| | repository | role |
|---|---|---|
| 🟢 | [`multimate-contracts`](https://github.com/M-ultimate/multimate-contracts) | Single source of truth for every interface |
| 🟢 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Control plane: PKI, mTLS, RBAC, hash-chained audit |
| 🟢 | [`multimate-agent`](https://github.com/M-ultimate/multimate-agent) | Zero-shell Linux agent over mutual TLS |
| 🟢 | [`multimate-collector`](https://github.com/M-ultimate/multimate-collector) | Agentless SNMPv3, Syslog and LLDP collection |
| 🟢 | [`multimate-console`](https://github.com/M-ultimate/multimate-console) | Web command center |
| 🟢 | [`multimate-cli`](https://github.com/M-ultimate/multimate-cli) | Command line for operators |
| 🟢 | [`multimate-plugin-sdk`](https://github.com/M-ultimate/multimate-plugin-sdk) | Build, sign and verify plugins |
| 🟢 | [`multimate-plugins-community`](https://github.com/M-ultimate/multimate-plugins-community) | Community plugins and examples |
| ◀ | [`multimate-docs`](https://github.com/M-ultimate/multimate-docs) | Specification, decisions, diagrams |
| 🟢 | [`multimate-deployment`](https://github.com/M-ultimate/multimate-deployment) | Install, lab and end-to-end test |

## Responsible use

> [!WARNING]
> M-Ultimate Eye of God is a **governance and administration platform for infrastructure you own or are explicitly authorised to manage**. Discovery only targets declared ranges; every action is authenticated, approved and recorded in a hash-chained audit log. Using it against systems without authorisation is illegal and outside the scope of this project.

## Contributing

```text
[1] read CONTRIBUTING.md        [2] make check must pass
[3] sign the CLA (bot asks)    [4] vulnerabilities → SECURITY.md, never public issues
```

<div align="center"><sub><code>M-ULTIMATE // EYE OF GOD</code> · Apache-2.0 · <a href="https://github.com/M-ultimate">github.com/M-ultimate</a></sub></div>
