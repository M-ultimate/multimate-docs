#!/usr/bin/env python3
"""Generates the terminal-style README and SVG banner of every M-Ultimate repository.

    python3 tools/readme_kit.py ../        # parent folder holding the 14 sibling checkouts

Writes <repo>/README.md and <repo>/.github/assets/banner.svg. Edit REPOS below, never the
generated files by hand.
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

import pyfiglet

ORG = "M-ultimate"
LOGO = pyfiglet.figlet_format("M-ULTIMATE", font="ansi_shadow", width=200).rstrip("\n").split("\n")

# ----------------------------------------------------------------------------- content
REPOS: dict[str, dict] = {
    "multimate-contracts": dict(
        module="CONTRACTS", public=True, lang=("Protobuf", "OpenAPI_3.1", "WIT", "C_ABI"), licence="Apache--2.0",
        status="v0.1-dev", tagline="Single source of truth for every interface",
        prompt="make check",
        output=["[+] openapi: ok", "[+] plugin manifest schema: ok", "[+] errors: 24 codes, capabilities: 36: ok",
                "[+] C header: ok", "[+] multimate-proto (Rust) built"],
        about="Every wire format of M-Ultimate Eye of God lives here. The other repositories generate their "
              "types from these files and never define a protocol themselves.",
        features=[
            ("gRPC", "Enrollment, agent and collector services in `proto/multimate/*/v1`"),
            ("REST", "OpenAPI 3.1 spec of the public API used by the console and the CLI"),
            ("Plugins", "Manifest JSON Schema, WASM interface (WIT) and native C ABI"),
            ("Errors", "Stable `MU-<DOMAIN>-<NNN>` codes mapped to HTTP and gRPC"),
            ("Editions", "Declarative capabilities with their minimum edition"),
            ("Bindings", "Rust crate `multimate-proto` and Go module `gen/go`"),
        ],
        install=["git clone https://github.com/M-ultimate/multimate-contracts",
                 "cd multimate-contracts && make check"],
        usage=[("Validate every contract", "make check"),
               ("Regenerate the Go stubs", "make gen-go"),
               ("Use from Rust", 'multimate-proto = { git = "https://github.com/M-ultimate/multimate-contracts" }'),
               ("Use from Go", "go get github.com/M-ultimate/multimate-contracts/gen/go")],
        tree=["proto/multimate/{common,enrollment,agent,collector,events}/v1", "openapi/multimate.v1.yaml",
              "schemas/plugin-manifest.v1.json", "wit/multimate-plugin.wit", "include/multimate_plugin.h",
              "errors/codes.yaml", "capabilities/capabilities.yaml", "rust/   gen/go/   tools/"],
        notes="SemVer. Additive change → minor. Breaking change → new package version (`multimate.agent.v2`) "
              "and major release; `buf breaking` blocks it on every pull request.",
    ),
    "multimate-core": dict(
        module="CORE", public=True, lang=("Rust",), licence="AGPL--3.0_|_Apache--2.0", status="v0.1-dev",
        tagline="Control plane: PKI, mTLS, RBAC, hash-chained audit",
        prompt="multimate-server serve",
        output=["[*] loaded internal CA  fp=8e58b831…0d4228", "[+] REST API listening      127.0.0.1:8080",
                "[+] gRPC enrollment (TLS)   0.0.0.0:8444", "[+] gRPC agents (mTLS)      0.0.0.0:8445",
                "[+] audit chain valid: 8 entries"],
        about="The server every agent and collector talks to. It issues short-lived certificates, checks every "
              "request against RBAC, and writes every state change to an append-only, hash-chained audit log.",
        features=[
            ("PKI", "Internal CA; certificate CN forced to the server-assigned id; 30-day certs"),
            ("Enrollment", "One-time tokens (hash stored), CA pinning, refusals audited"),
            ("mTLS", "Identity from the client certificate only; revoked serials refused on the next call"),
            ("RBAC", "7 roles, `domain.verb` permissions, argon2id passwords, 8 h sessions"),
            ("Audit", "`hash = SHA-256(prev ‖ entry)`; UPDATE/DELETE blocked by trigger; `verify-audit`"),
            ("Storage", "PostgreSQL 16, TimescaleDB hypertables when available"),
        ],
        install=["git clone https://github.com/M-ultimate/multimate-core && cd multimate-core",
                 "cargo build --release -p multimate-server"],
        usage=[("Create the first owner", "MULTIMATE_BOOTSTRAP_PASSWORD=… multimate-server bootstrap-owner --username admin"),
               ("Run the server", "MULTIMATE_DATABASE_URL=postgres://… multimate-server serve"),
               ("Verify the audit chain", "multimate-server verify-audit"),
               ("Build the image", "docker build -t multimate-server .")],
        tree=["server/            multimate-server (AGPL-3.0)", "server/migrations/ PostgreSQL schema",
              "crates/multimate-pki     internal CA (Apache-2.0)", "crates/multimate-audit   hash chain (Apache-2.0)"],
        notes="Depends on multimate-contracts only. Never depends on a private repository.",
    ),
    "multimate-agent": dict(
        module="AGENT", public=True, lang=("Rust",), licence="Apache--2.0", status="v0.1-dev",
        tagline="Zero-shell Linux agent over mutual TLS",
        prompt="multimate-agent run",
        output=["[*] agent starting  id=01a282a6-4428…", "[+] mTLS session established  localhost:8445",
                "[+] heartbeat ok (next in 30s)", "[+] inventory sent: 3 interfaces", "[+] metrics pushed: 5 series"],
        about="Enrolls once with a one-time token, then reports heartbeat, inventory and metrics. It reads "
              "`/proc`, `/sys` and `/etc` only and never runs a shell.",
        features=[
            ("Enrollment", "Key generated on the machine (0600), CA fingerprint checked before first contact"),
            ("Telemetry", "CPU, memory, load, uptime, interfaces, machine-id, OS facts"),
            ("Renewal", "Certificate renewed automatically before expiry"),
            ("Revocation", "Stops cleanly when the server revokes its certificate"),
            ("Hardening", "systemd unit with DynamicUser, ProtectSystem=strict, no capabilities"),
            ("Actions", "Only predefined, server-signed actions (milestone M3); never free-form commands"),
        ],
        install=["git clone https://github.com/M-ultimate/multimate-agent && cd multimate-agent",
                 "cargo build --release && sudo install target/release/multimate-agent /usr/local/bin/"],
        usage=[("Enroll", "MULTIMATE_ENROLL_TOKEN=… multimate-agent enroll --server <host> --ca-file ca.pem --ca-fingerprint <sha256>"),
               ("Run", "multimate-agent run"),
               ("Install as a service", "sudo cp packaging/systemd/multimate-agent.service /etc/systemd/system/ && sudo systemctl enable --now multimate-agent"),
               ("Inspect what would be sent", "multimate-agent facts")],
        tree=["src/main.rs     enroll / run / facts", "src/facts.rs    /proc, /sys, /etc", "src/metrics.rs  samplers",
              "src/store.rs    key and certificate storage", "packaging/systemd/"],
        notes="Linux x86_64 and arm64. Windows lands in v0.2.",
    ),
    "multimate-collector": dict(
        module="COLLECTOR", public=True, lang=("Go",), licence="Apache--2.0", status="v0.1-dev",
        tagline="Agentless SNMPv3, Syslog and LLDP collection",
        prompt="multimate-collector run -config collector.json",
        output=["[*] targets from server: 20 declared devices", "[+] Switch-07  SNMPv3 authPriv  48 ifaces  3 LLDP neighbours",
                "[+] fw01       SNMPv3 authPriv  12 ifaces", "[+] syslog :5514  1 024 msg/s accepted",
                "[-] 10.0.9.4   not declared: datagram dropped"],
        about="Polls network equipment that an administrator declared, receives its syslog, and reports to the "
              "core over mutual TLS.",
        features=[
            ("SNMPv3", "authPriv only (SHA-256 + AES); v1/v2c communities deliberately unsupported"),
            ("IF-MIB", "Interfaces, MAC, speed, admin and oper status"),
            ("LLDP", "Neighbours feed the topology graph"),
            ("Syslog", "RFC 3164 + 5424 parser; datagrams from undeclared peers dropped"),
            ("Scope", "Polls only targets returned by the server, never a free network scan"),
            ("Secrets", "Credentials read from environment variables named in the config"),
        ],
        install=["git clone https://github.com/M-ultimate/multimate-contracts",
                 "git clone https://github.com/M-ultimate/multimate-collector && cd multimate-collector",
                 "make build"],
        usage=[("Enroll", "MULTIMATE_ENROLL_TOKEN=… multimate-collector enroll -config /etc/multimate/collector.json"),
               ("Run", "multimate-collector run -config /etc/multimate/collector.json")],
        tree=["cmd/multimate-collector   main", "internal/snmp             SNMPv3 poller", "internal/syslog           RFC 3164/5424 receiver"],
        notes="The server side of `CollectorService` lands in milestone M2.",
    ),
    "multimate-console": dict(
        module="CONSOLE", public=True, lang=("TypeScript", "React"), licence="AGPL--3.0", status="planned_M4",
        tagline="Web command center",
        prompt="npm run dev",
        output=["[*] milestone M4: not started", "[ ] console-core      inventory, agents, audit, users",
                "[ ] console-topology  2D graph from /v1/topology", "[ ] console-security  alerts, incidents, revocations",
                "[ ] console-3d        v0.4"],
        about="The web interface of M-Ultimate Eye of God, built only on the public REST API so it stays fully "
              "usable without an Enterprise subscription.",
        features=[
            ("API", "Client generated from multimate-contracts OpenAPI"),
            ("Modules", "core, topology, security, 3D: each loadable on its own"),
            ("Security", "No secret ever stored in the browser"),
            ("Topology", "2D first, 3D in v0.4"),
        ],
        install=["git clone https://github.com/M-ultimate/multimate-console"],
        usage=[("Status", "Milestone M4. Follow multimate-docs/status.md")],
        tree=["(empty until milestone M4)"],
        notes="Planned stack: TypeScript, React, Vite.",
    ),
    "multimate-cli": dict(
        module="CLI", public=True, lang=("Go",), licence="Apache--2.0", status="v0.1-dev",
        tagline="Command line for operators",
        prompt="multimate agent list",
        output=["ID                                    KIND   STATUS   VERSION    LAST HEARTBEAT",
                "01a282a6-4428-7030-8a9c-1d4a630e9681  agent  online   0.1.0-dev  4s ago",
                "01a280af-33e4-75ea-a8b0-bf44b55dd9d0  agent  revoked  0.1.0-dev  2026-12-16 21:08"],
        about="`multimate`, written in Go with the standard library only, talks to the core through the public REST API.",
        features=[
            ("Sessions", "Bearer token stored 0600 in your config directory"),
            ("Inventory", "`asset list`, `asset inspect`, `topology`"),
            ("Agents", "`agent list`, `agent revoke --reason` (audited)"),
            ("Enrollment", "`enroll-token create` writes the CA file and prints the agent command"),
            ("Audit", "`audit search`, `audit verify`"),
            ("Editions", "Unavailable modules fail with `MU-CAP-001`"),
        ],
        install=["go install github.com/M-ultimate/multimate-cli/cmd/multimate@latest"],
        usage=[("Log in", "multimate login --server http://127.0.0.1:8080 --user admin"),
               ("List assets", "multimate asset list --kind server"),
               ("Issue an enrollment token", "multimate enroll-token create --component agent"),
               ("Revoke an agent", 'multimate agent revoke <id> --reason "stolen laptop"'),
               ("Verify the audit chain", "multimate audit verify")],
        tree=["cmd/multimate     entry point", "internal/api      REST client"],
        notes="No third-party dependency: easy to audit and to cross-compile.",
    ),
    "multimate-plugin-sdk": dict(
        module="PLUGIN-SDK", public=True, lang=("Python", "Rust_(M3)", "TypeScript_(M4)"), licence="Apache--2.0",
        status="v0.1-dev", tagline="Build, sign and verify plugins",
        prompt="multimate-plugin sign network.example.ping --key publisher.key",
        output=["[+] manifest valid", "[+] entrypoint sha256=4f1c…9a2e", "[+] signed network.example.ping 0.1.0",
                "[+] OK: signed by trusted key"],
        about="Everything a third party needs to build a plugin without access to any private code.",
        features=[
            ("Scaffold", "`init` creates a valid manifest and a WASM placeholder"),
            ("Validate", "Manifest checked against the contracts JSON Schema"),
            ("Digest", "SHA-256 of the entrypoint, path escape refused"),
            ("Sign", "Ed25519 over the canonical manifest"),
            ("Verify", "Against a trusted key only: re-signing with another key fails"),
        ],
        install=["git clone https://github.com/M-ultimate/multimate-plugin-sdk && cd multimate-plugin-sdk/python",
                 'pip install -e ".[test]"'],
        usage=[("Create a publisher key", "multimate-plugin keygen --out publisher"),
               ("Scaffold a plugin", "multimate-plugin init network.example.ping"),
               ("Sign", "multimate-plugin sign network.example.ping --key publisher.key"),
               ("Verify", "multimate-plugin verify network.example.ping --pub publisher.pub")],
        tree=["python/       multimate-plugin CLI and library", "rust/         WASM bindings (M3)", "typescript/   console extensions (M4)"],
        notes="The vendored manifest schema is compared with multimate-contracts on every CI run.",
    ),
    "multimate-plugins-community": dict(
        module="PLUGINS", public=True, lang=("C", "WASM"), licence="Apache--2.0", status="v0.1-dev",
        tagline="Community plugins and examples",
        prompt="make -C examples/hello-native test",
        output=["[*] dlopen ./libhello.so", "[+] ABI v1 accepted, wrong ABI refused",
                "[+] plugin examples.hello-native 0.1.0: 1 assets discovered"],
        about="Plugins maintained by the community and the core team, each with a declared risk level.",
        features=[
            ("Categories", "network, endpoint, cloud, monitoring, ticketing, visualization"),
            ("Manifest", "Every manifest validated in CI with multimate-plugin"),
            ("Risk", "0 = WASM read-only … 5 = native C ABI"),
            ("Example", "`examples/hello-native`: C ABI loaded through dlopen"),
        ],
        install=["git clone https://github.com/M-ultimate/multimate-contracts",
                 "git clone https://github.com/M-ultimate/multimate-plugins-community"],
        usage=[("Build and test the C example", "make -C examples/hello-native test")],
        tree=["network/ endpoint/ cloud/ monitoring/ ticketing/ visualization/", "examples/hello-native/"],
        notes="Production plugins should be WASM; native plugins are accepted here only as examples.",
    ),
    "multimate-docs": dict(
        module="DOCS", public=True, lang=("Markdown", "draw.io"), licence="Apache--2.0", status="v0.1-dev",
        tagline="Specification, decisions, diagrams",
        prompt="cat status.md",
        output=["[+] M1 enrollment + mTLS + revocation + audit: done", "[~] M2 collector service, config backup: next",
                "[ ] M3 TOTP, approved actions, WASM host", "[ ] M4 console", "[ ] M5 release v0.1"],
        about="The written reference of M-Ultimate Eye of God: what v0.1 is, why it is built this way, and how far it got.",
        features=[
            ("Spec", "`spec/spec-v0.1.md`: scope, languages, data model, contracts, security, acceptance"),
            ("Status", "`status.md`: what works, what is next"),
            ("ADR", "Languages, repository layout"),
            ("Diagrams", "draw.io SVG: components, data model, enrollment, plugin lifecycle"),
        ],
        install=["git clone https://github.com/M-ultimate/multimate-docs"],
        usage=[("Regenerate diagrams", "python3 tools/diagrams.py"),
               ("Regenerate every README of the organisation", "python3 tools/readme_kit.py ..")],
        tree=["spec/   status.md   adr/   architecture/   tools/"],
        notes="Diagrams open in diagrams.net for editing.",
    ),
    "multimate-deployment": dict(
        module="DEPLOYMENT", public=True, lang=("Docker", "systemd", "Bash"), licence="Apache--2.0", status="v0.1-dev",
        tagline="Install, lab and end-to-end test",
        prompt="./lab/e2e.sh",
        output=["[+] enrolled as 01a282a6-4428… (asset 01a282a6-4425…)", "[+] token reuse refused: MU-ENR-001",
                "[+] agent online, 3 interfaces, 5 metric series", "[+] revoked agent stopped", "[+] tampered audit entry 3 detected"],
        about="Everything needed to run M-Ultimate Eye of God on one host, and the test that proves the chain works end to end.",
        features=[
            ("Compose", "PostgreSQL 16 + TimescaleDB and multimate-server"),
            ("systemd", "Hardened agent unit"),
            ("Lab", "Login, token, CA pinning, enrollment, mTLS telemetry, revocation, audit tamper detection"),
            ("Nightly", "e2e workflow against the main branch of every repository"),
        ],
        install=["git clone https://github.com/M-ultimate/multimate-deployment && cd multimate-deployment",
                 "cp compose/.env.example compose/.env   # set real passwords"],
        usage=[("Start", "docker compose -f compose/compose.yaml --env-file compose/.env up -d"),
               ("Create the owner", "docker compose -f compose/compose.yaml exec server multimate-server bootstrap-owner --username admin"),
               ("End-to-end test", "./lab/e2e.sh")],
        tree=["compose/   systemd/   lab/"],
        notes="REST is published on 127.0.0.1 only: put a TLS reverse proxy in front of it.",
    ),
    "multimate-enterprise": dict(
        module="ENTERPRISE", public=False, lang=("Rust", "Go"), licence="Proprietary", status="private",
        tagline="Enterprise Edition modules",
        prompt="ls",
        output=["ha/  multi-region/  multi-tenant/  pam/  grc/  advanced-siem/  advanced-soar/",
                "digital-twin/  enterprise-3d/  enterprise-ai/  cost-governance/  supplier-governance/",
                "enterprise-api/  enterprise-console/  docs/internal/"],
        about="Commercial modules of M-Ultimate Eye of God Enterprise Edition, and the original vision documents.",
        features=[
            ("Rule", "Depends on tagged public releases; never copies their code"),
            ("Integration", "Plugs in as services or plugins, never as `if edition == enterprise` in the core"),
            ("Docs", "`docs/internal/`: vision V1/V2, plugin architecture, two-edition plan, repository plan"),
        ],
        install=["git clone https://github.com/M-ultimate/multimate-enterprise   # organisation members only"],
        usage=[("Status", "Modules not started; see docs/internal/")],
        tree=["<module>/README.md for each planned module", "docs/internal/sources/"],
        notes="Confidential. Nothing here is ever published.",
    ),
    "multimate-enterprise-connectors": dict(
        module="CONNECTORS", public=False, lang=("Rust", "Go", "WASM"), licence="Proprietary", status="private",
        tagline="Certified proprietary connectors",
        prompt="ls",
        output=["network/  firewall/  cloud/  identity/  edr/  siem/  virtualization/  storage/  industrial/"],
        about="Vendor connectors built with the public plugin SDK and certified before entering the Enterprise registry.",
        features=[
            ("Certification", "Permission review, per-model compatibility, security tests, behavioural analysis"),
            ("Release", "Quarantine period, signed release, revocation procedure"),
        ],
        install=["git clone https://github.com/M-ultimate/multimate-enterprise-connectors   # organisation members only"],
        usage=[("Status", "No connector yet")],
        tree=["<category>/README.md"],
        notes="Confidential.",
    ),
    "multimate-security-services": dict(
        module="SECURITY", public=False, lang=("Rust",), licence="Proprietary", status="private",
        tagline="Advanced SIEM, SOAR, PAM, HSM/KMS",
        prompt="ls",
        output=["siem/  soar/  threat-intel/  pam/  hsm-kms/  evidence/"],
        about="Advanced security services of the Enterprise Edition. The Standard edition keeps mTLS, machine "
              "identity, RBAC, basic audit and signature validation in the public core.",
        features=[
            ("SIEM/SOAR", "Correlation, playbooks, threat intelligence"),
            ("PAM", "Privileged sessions, just-in-time access"),
            ("Keys", "HSM and KMS integration, advanced evidence"),
        ],
        install=["git clone https://github.com/M-ultimate/multimate-security-services   # organisation members only"],
        usage=[("Status", "Not started")],
        tree=["siem/ soar/ threat-intel/ pam/ hsm-kms/ evidence/"],
        notes="Confidential.",
    ),
    "multimate-release": dict(
        module="RELEASE", public=False, lang=("YAML", "CI"), licence="Proprietary", status="private",
        tagline="Assembly, signing, SBOM, channels",
        prompt="cat compatibility.yaml",
        output=['releases: "0.1.0": status: in-development', "  multimate-contracts: main   multimate-core: main",
                "channels: [stable, lts, security, candidate, beta, nightly]"],
        about="Assembles, signs and publishes the Standard and Enterprise releases from exact tags of every repository.",
        features=[
            ("Matrix", "`compatibility.yaml`: the tags that make up each release"),
            ("Supply chain", "Signed artefacts, SBOM, provenance, fast revocation"),
            ("Channels", "stable, LTS, security, candidate, beta, nightly"),
        ],
        install=["git clone https://github.com/M-ultimate/multimate-release   # organisation members only"],
        usage=[("Status", "Release tooling lands with milestone M5")],
        tree=["compatibility.yaml   README.md"],
        notes="Confidential.",
    ),
}

ORDER = list(REPOS)


# ----------------------------------------------------------------------------- banner
def banner_svg(name: str, r: dict) -> str:
    w, h = 1000, 330
    accent = "#00ff9c" if r["public"] else "#ff3b5c"
    accent2 = "#00d1ff" if r["public"] else "#ff9f1c"
    tag = "PUBLIC" if r["public"] else "RESTRICTED"
    lines = []
    y0 = 88
    for i, line in enumerate(LOGO):
        lines.append(f'<text x="40" y="{y0 + i * 14.6}" class="logo" xml:space="preserve">{html.escape(line)}</text>')
    prompt = html.escape(r["prompt"])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{accent}"/><stop offset="1" stop-color="{accent2}"/>
    </linearGradient>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#ffffff" fill-opacity="0.025"/>
    </pattern>
    <style>
      .logo {{ font: 700 12.5px 'DejaVu Sans Mono','Menlo','Consolas',monospace; fill: url(#g); }}
      .mono {{ font: 14px 'DejaVu Sans Mono','Menlo','Consolas',monospace; }}
      .small {{ font: 12px 'DejaVu Sans Mono','Menlo','Consolas',monospace; }}
    </style>
  </defs>
  <rect width="{w}" height="{h}" rx="12" fill="#0a0e14"/>
  <rect width="{w}" height="{h}" rx="12" fill="url(#scan)"/>
  <rect width="{w}" height="34" rx="12" fill="#151b24"/>
  <rect y="22" width="{w}" height="12" fill="#151b24"/>
  <circle cx="22" cy="17" r="6" fill="#ff5f57"/><circle cx="42" cy="17" r="6" fill="#febc2e"/><circle cx="62" cy="17" r="6" fill="#28c840"/>
  <text x="{w / 2}" y="22" text-anchor="middle" class="small" fill="#8b98a9">root@eye-of-god: ~/{html.escape(name)}</text>
  {''.join(lines)}
  <text x="740" y="104" class="mono" fill="#c9d1d9" font-weight="700">EYE OF GOD</text>
  <text x="740" y="126" class="small" fill="#8b98a9">One Platform. Every Device.</text>
  <text x="740" y="144" class="small" fill="#8b98a9">Total Governance.</text>
  <rect x="40" y="208" width="{len(r['module']) * 9 + 24}" height="26" rx="4" fill="none" stroke="{accent}" stroke-width="1.5"/>
  <text x="52" y="226" class="mono" fill="{accent}" font-weight="700">{html.escape(r["module"])}</text>
  <text x="{len(r['module']) * 9 + 80}" y="226" class="mono" fill="#c9d1d9">{html.escape(r["tagline"])}</text>
  <rect x="{w - 150}" y="208" width="110" height="26" rx="4" fill="{accent}" fill-opacity="0.12" stroke="{accent}" stroke-width="1"/>
  <text x="{w - 95}" y="226" text-anchor="middle" class="small" fill="{accent}" font-weight="700">{tag}</text>
  <text x="40" y="285" class="mono" xml:space="preserve"><tspan fill="{accent}">┌──(</tspan><tspan fill="#5fafff">root㉿eog</tspan><tspan fill="{accent}">)-[</tspan><tspan fill="#c9d1d9">~/{html.escape(name)}</tspan><tspan fill="{accent}">]</tspan></text>
  <text x="40" y="306" class="mono" xml:space="preserve"><tspan fill="{accent}">└─</tspan><tspan fill="#5fafff">#</tspan><tspan fill="#c9d1d9"> {prompt}</tspan><tspan fill="{accent}">█<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" repeatCount="indefinite"/></tspan></text>
</svg>
'''


# ----------------------------------------------------------------------------- README
def _esc(t: str) -> str:
    # shields.io: a single "-" separates fields; a literal dash is "--".
    return re.sub(r"(?<!-)-(?!-)", "--", t).replace(" ", "_").replace("|", "%7C")


def badge(label: str, msg: str, color: str, logo: str | None = None) -> str:
    q = f"https://img.shields.io/badge/{_esc(label)}-{_esc(msg)}-{color}?style=for-the-badge&labelColor=0a0e14"
    if logo:
        q += f"&logo={logo}&logoColor=white"
    return f'<img alt="{label} {msg}" src="{q}">'


LOGOS = {"Rust": "rust", "Go": "go", "Python": "python", "TypeScript": "typescript", "React": "react",
         "C": "c", "Docker": "docker", "Markdown": "markdown", "WASM": "webassembly", "Bash": "gnubash"}


def readme(name: str, r: dict) -> str:
    accent = "00ff9c" if r["public"] else "ff3b5c"
    badges = [badge("status", r["status"], accent), badge("licence", r["licence"], "5fafff")]
    for lang in r["lang"]:
        badges.append(badge("lang", lang, "30363d", LOGOS.get(lang.split("_")[0])))
    if r["public"] and name != "multimate-console":
        wf = "e2e" if name == "multimate-deployment" else "ci"
        badges.append(f'<a href="https://github.com/{ORG}/{name}/actions"><img alt="CI" '
                      f'src="https://img.shields.io/github/actions/workflow/status/{ORG}/{name}/{wf}.yml?branch=main&style=for-the-badge&labelColor=0a0e14&label=ci"></a>')
    out = [f'<div align="center">', "",
           f'<img src=".github/assets/banner.svg" alt="M-Ultimate Eye of God — {r["module"]}" width="100%">', "",
           " ".join(badges), "",
           f'**`{name}`** · {r["tagline"]}', "", "</div>", "", "---", ""]
    out += ["```console", f'┌──(root㉿eog)-[~/{name}]', f'└─# {r["prompt"]}'] + r["output"] + ["```", ""]
    out += ["## ⟦ about ⟧", "", r["about"], ""]
    if not r["public"]:
        out += ["> [!CAUTION]", "> **Restricted repository.** Proprietary and confidential: never copy its content into a public repository.", ""]
    out += ["## ⟦ features ⟧", "", "| | |", "|---|---|"]
    out += [f"| **`{k}`** | {v} |" for k, v in r["features"]] + [""]
    out += ["## ⟦ install ⟧", "", "```bash"] + r["install"] + ["```", ""]
    out += ["## ⟦ usage ⟧", ""]
    for title, cmd in r["usage"]:
        out += [f"**[+]** {title}", "", "```bash", cmd, "```", ""]
    out += ["## ⟦ layout ⟧", "", "```text"] + r["tree"] + ["```", ""]
    if r.get("notes"):
        out += [f"> [!NOTE]", f"> {r['notes']}", ""]
    out += ["## ⟦ ecosystem ⟧", "", "| repo | role | |", "|---|---|---|"]
    for other in ORDER:
        o = REPOS[other]
        if not r["public"] or o["public"]:
            here = " ◀ you are here" if other == name else ""
            vis = "🟢" if o["public"] else "🔒"
            out.append(f"| {vis} [`{other}`](https://github.com/{ORG}/{other}) | {o['tagline']} | {here} |")
    out += ["", "## ⟦ responsible use ⟧", "",
            "> [!WARNING]",
            "> M-Ultimate Eye of God is a **governance and administration platform for infrastructure you own or are "
            "explicitly authorised to manage**. Discovery only targets declared ranges, every action is authenticated, "
            "approved and recorded in a hash-chained audit log. Using it against systems without authorisation is illegal "
            "and outside the scope of this project.", ""]
    if r["public"]:
        out += ["## ⟦ contribute ⟧", "",
                "```text",
                "[1] read CONTRIBUTING.md        [2] make check must pass",
                "[3] sign the CLA (bot asks)    [4] security issues → SECURITY.md, never public issues",
                "```", ""]
    out += ['<div align="center">', "",
            f'<sub><code>M-ULTIMATE // EYE OF GOD</code> · {r["licence"].replace("--", "-").replace("_|_", " | ").replace("_", " ")} · '
            f'<a href="https://github.com/{ORG}">github.com/{ORG}</a></sub>', "", "</div>", ""]
    return "\n".join(out)


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "..").resolve()
    for name, r in REPOS.items():
        repo = root / name
        if not repo.is_dir():
            print(f"skip {name}: {repo} not found")
            continue
        (repo / ".github/assets").mkdir(parents=True, exist_ok=True)
        (repo / ".github/assets/banner.svg").write_text(banner_svg(name, r), encoding="utf-8")
        (repo / "README.md").write_text(readme(name, r), encoding="utf-8")
        print(f"wrote {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
