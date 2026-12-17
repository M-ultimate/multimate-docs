#!/usr/bin/env python3
"""Generates the terminal-style README and SVG banner of every M-Ultimate repository.

    python3 tools/readme_kit.py ../        # parent folder holding the 14 sibling checkouts

Writes <repo>/README.md and <repo>/.github/assets/banner.svg in the kali.org/tools page layout.
Help outputs come from tools/help/*.txt (captured from the real binaries). Edit REPOS below, never the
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
# Layout of every README follows the kali.org/tools tool pages:
#   description · links · "Packages & Binaries" index · per package: installed size,
#   how to install, dependencies · per binary: `root@kali:~# <tool> -h` with its REAL output
#   (captured in tools/help/) · usage example.
HELP = Path(__file__).resolve().parent / "help"
GH = f"https://github.com/{ORG}"


def H(name: str) -> str:
    return (HELP / f"{name}.txt").read_text(encoding="utf-8").rstrip("\n")


def B(name, desc, helps, example=None):
    return dict(name=name, desc=desc, helps=helps, example=example)


def P(name, desc, size, install, deps, binaries=(), kind="tool"):
    return dict(name=name, desc=desc, size=size, install=install, deps=deps, binaries=list(binaries), kind=kind)


REPOS: dict[str, dict] = {
    "multimate-contracts": dict(
        module="CONTRACTS", public=True, lang=("Protobuf", "OpenAPI", "WIT", "C"), licence="Apache-2.0",
        status="v0.1-dev", tagline="Single source of truth for every interface", prompt="make check",
        about="multimate-contracts holds every wire format of M-Ultimate Eye of God: gRPC services, the REST "
              "API, the plugin manifest, the WASM and C plugin interfaces, error codes and edition capabilities. "
              "All other repositories generate their types from here and never define a protocol themselves.",
        packages=[
            P("multimate-contracts", "Protobuf, OpenAPI 3.1, JSON Schema, WIT, C ABI, error codes, capabilities.",
              "504 KB", ["git clone https://github.com/M-ultimate/multimate-contracts"],
              ["python3", "python3-yaml", "python3-jsonschema", "openapi-spec-validator (pip)", "gcc",
               "protobuf-compiler + protoc-gen-go + protoc-gen-go-grpc (only for `make gen-go`)"],
              [B("check_contracts", "Validates OpenAPI, the manifest schema, error codes, capabilities and the C header.",
                 [("make check", "contracts")])], kind="source"),
            P("multimate-proto", "Rust types and gRPC stubs generated at build time from `proto/`.", "library",
              ['cargo add multimate-proto --git https://github.com/M-ultimate/multimate-contracts'],
              ["rustc (stable)", "protoc (vendored by the build)"], kind="library"),
            P("multimate-contracts/gen/go", "Go types and gRPC stubs, regenerated and committed by CI.", "library",
              ["go get github.com/M-ultimate/multimate-contracts/gen/go@main"],
              ["golang >= 1.22", "google.golang.org/grpc", "google.golang.org/protobuf"], kind="library"),
        ],
    ),
    "multimate-core": dict(
        module="CORE", public=True, lang=("Rust",), licence="AGPL-3.0 | Apache-2.0", status="v0.1-dev",
        tagline="Control plane: PKI, mTLS, RBAC, hash-chained audit", prompt="multimate-server serve",
        about="multimate-server is the control plane of M-Ultimate Eye of God. It issues short-lived client "
              "certificates from an internal CA, enrolls agents with one-time tokens, authenticates them by mutual "
              "TLS, checks every REST call against RBAC and writes every state change to an append-only, "
              "hash-chained audit log stored in PostgreSQL.",
        packages=[
            P("multimate-server", "Control plane: REST API, gRPC enrollment (TLS) and agent services (mTLS).",
              "7.83 MB", ["cargo install --locked --git https://github.com/M-ultimate/multimate-core multimate-server"],
              ["libc6", "libgcc-s1", "postgresql-16 (server, may be remote)", "timescaledb (optional)"],
              [B("multimate-server", "M-Ultimate Control Plane",
                 [("multimate-server -h", "server"), ("multimate-server serve -h", "server-serve"),
                  ("multimate-server bootstrap-owner -h", "server-bootstrap-owner"),
                  ("multimate-server verify-audit -h", "server-verify-audit")],
                 example="server-example")]),
            P("multimate-pki", "Internal CA: CN forced to the server-assigned id, 30-day client certificates.", "library",
              ['cargo add multimate-pki --git https://github.com/M-ultimate/multimate-core'], ["rustc (stable)"], kind="library"),
            P("multimate-audit", "Audit hash chain: `hash = SHA-256(prev_hash ‖ canonical entry)` and its verification.",
              "library", ['cargo add multimate-audit --git https://github.com/M-ultimate/multimate-core'],
              ["rustc (stable)"], kind="library"),
        ],
    ),
    "multimate-agent": dict(
        module="AGENT", public=True, lang=("Rust",), licence="Apache-2.0", status="v0.1-dev",
        tagline="Zero-shell Linux agent over mutual TLS", prompt="multimate-agent run",
        about="multimate-agent enrolls a Linux host once with a one-time token, then reports heartbeat, "
              "inventory, interfaces and metrics to multimate-server over mutual TLS. It reads `/proc`, `/sys` "
              "and `/etc` only, never runs a shell, generates its private key on the machine and refuses a CA "
              "whose SHA-256 does not match the fingerprint given with the token.",
        packages=[
            P("multimate-agent", "Linux host agent: enrollment, heartbeat, inventory, metrics, certificate renewal.",
              "4.90 MB", ["cargo install --locked --git https://github.com/M-ultimate/multimate-agent",
                          "sudo cp packaging/systemd/multimate-agent.service /etc/systemd/system/"],
              ["libc6", "libgcc-s1", "systemd (for the hardened unit)"],
              [B("multimate-agent", "M-Ultimate agent",
                 [("multimate-agent -h", "agent"), ("multimate-agent enroll -h", "agent-enroll"),
                  ("multimate-agent run -h", "agent-run"), ("multimate-agent facts -h", "agent-facts")],
                 example="agent-example")]),
        ],
    ),
    "multimate-collector": dict(
        module="COLLECTOR", public=True, lang=("Go",), licence="Apache-2.0", status="v0.1-dev",
        tagline="Agentless SNMPv3, Syslog and LLDP collection", prompt="multimate-collector run",
        about="multimate-collector polls the network equipment an administrator declared (SNMPv3 authPriv only, "
              "IF-MIB, LLDP neighbours), receives its syslog (RFC 3164 and 5424) and reports to multimate-server "
              "over mutual TLS. It never scans a network on its own: only targets returned by the server are polled.",
        packages=[
            P("multimate-collector", "Agentless collector for routers, switches, firewalls and access points.",
              "built by CI (not measured)",
              ["git clone https://github.com/M-ultimate/multimate-contracts",
               "git clone https://github.com/M-ultimate/multimate-collector && cd multimate-collector && make build"],
              ["libc6", "golang >= 1.22 (build)", "github.com/gosnmp/gosnmp", "google.golang.org/grpc"],
              [B("multimate-collector", "M-Ultimate Eye of God agentless collector",
                 [("multimate-collector -h", "collector")])]),
        ],
    ),
    "multimate-console": dict(
        module="CONSOLE", public=True, lang=("TypeScript", "React"), licence="AGPL-3.0", status="planned M4",
        tagline="Web command center", prompt="npm run dev",
        about="multimate-console will be the web interface of M-Ultimate Eye of God, built only on the public REST "
              "API (client generated from multimate-contracts OpenAPI) so that it stays fully usable without an "
              "Enterprise subscription. Milestone M4: not started.",
        packages=[
            P("multimate-console", "Web console: inventory, agents, audit, 2D topology, alerts and incidents.",
              "not built yet", ["git clone https://github.com/M-ultimate/multimate-console"],
              ["nodejs >= 20 (planned)", "multimate-server REST API"], kind="planned"),
        ],
    ),
    "multimate-cli": dict(
        module="CLI", public=True, lang=("Go",), licence="Apache-2.0", status="v0.1-dev",
        tagline="Command line for operators", prompt="multimate agent list",
        about="multimate is the command line of M-Ultimate Eye of God. Written in Go with the standard library "
              "only, it talks to multimate-server through the public REST API: sessions, inventory, agents, "
              "enrollment tokens, topology and the audit log. Modules that are not installed fail with MU-CAP-001.",
        packages=[
            P("multimate", "Operator command line for the M-Ultimate REST API.", "6.01 MB",
              ["go install github.com/M-ultimate/multimate-cli/cmd/multimate@latest"], ["libc6"],
              [B("multimate", "M-Ultimate Eye of God command line",
                 [("multimate -h", "cli"), ("multimate asset list -h", "cli-asset")])]),
        ],
    ),
    "multimate-plugin-sdk": dict(
        module="PLUGIN-SDK", public=True, lang=("Python",), licence="Apache-2.0", status="v0.1-dev",
        tagline="Build, sign and verify plugins", prompt="multimate-plugin sign network.example.ping --key publisher.key",
        about="multimate-plugin-sdk gives third parties everything needed to build a plugin without access to any "
              "private code: scaffold a manifest, validate it against the contracts schema, compute the "
              "entrypoint digest, sign with Ed25519 and verify against a trusted publisher key. Rust (WASM) and "
              "TypeScript bindings follow in milestones M3 and M4.",
        packages=[
            P("multimate-plugin", "Plugin author tooling: init, validate, sign, verify.", "60 KB",
              ["git clone https://github.com/M-ultimate/multimate-plugin-sdk",
               'cd multimate-plugin-sdk/python && pip install .'],
              ["python3 (>= 3.10)", "python3-jsonschema", "python3-cryptography"],
              [B("multimate-plugin", "M-Ultimate plugin SDK",
                 [("multimate-plugin -h", "sdk"), ("multimate-plugin keygen -h", "sdk-keygen"),
                  ("multimate-plugin init -h", "sdk-init"), ("multimate-plugin validate -h", "sdk-validate"),
                  ("multimate-plugin sign -h", "sdk-sign"), ("multimate-plugin verify -h", "sdk-verify")],
                 example="sdk-demo")]),
        ],
    ),
    "multimate-plugins-community": dict(
        module="PLUGINS", public=True, lang=("C", "WASM"), licence="Apache-2.0", status="v0.1-dev",
        tagline="Community plugins and examples", prompt="make -C examples/hello-native test",
        about="multimate-plugins-community collects plugins maintained by the community and the core team, each "
              "with a manifest validated in CI, a declared risk level (0 = WASM read-only … 5 = native) and tests. "
              "examples/hello-native shows the C ABI loaded through dlopen.",
        packages=[
            P("hello-native", "Example native plugin (C ABI, risk level 5) and its dlopen host test.", "16 KB",
              ["git clone https://github.com/M-ultimate/multimate-contracts",
               "git clone https://github.com/M-ultimate/multimate-plugins-community",
               "make -C multimate-plugins-community/examples/hello-native"],
              ["libc6", "gcc", "make", "multimate-contracts (include/multimate_plugin.h)"],
              [B("host_test", "Loads libhello.so, refuses a wrong ABI, delivers an event and reads health.",
                 [("make -C examples/hello-native test", "plugin")])]),
        ],
    ),
    "multimate-docs": dict(
        module="DOCS", public=True, lang=("Markdown", "draw.io"), licence="Apache-2.0", status="v0.1-dev",
        tagline="Specification, decisions, diagrams", prompt="cat status.md",
        about="multimate-docs is the written reference of M-Ultimate Eye of God: the v0.1 specification, the "
              "architecture decision records, the draw.io diagrams, the status of every milestone, and the "
              "generators of the diagrams and of every README of the organisation.",
        packages=[
            P("multimate-docs", "Specification, ADRs, diagrams, status, README and diagram generators.", "220 KB",
              ["git clone https://github.com/M-ultimate/multimate-docs"],
              ["python3", "python3-pyfiglet (README banners)", "diagrams.net (to edit the .drawio.svg files)"],
              [B("diagrams.py", "Regenerates architecture/*.drawio.svg.", [("python3 tools/diagrams.py", None)]),
               B("readme_kit.py", "Regenerates the README and banner of every repository from tools/help/.",
                 [("python3 tools/readme_kit.py ..", None)])], kind="source"),
        ],
    ),
    "multimate-deployment": dict(
        module="DEPLOYMENT", public=True, lang=("Docker", "Bash"), licence="Apache-2.0", status="v0.1-dev",
        tagline="Install, lab and end-to-end test", prompt="./lab/e2e.sh",
        about="multimate-deployment runs M-Ultimate Eye of God on a single host (PostgreSQL 16 + TimescaleDB and "
              "multimate-server) and holds the end-to-end test that proves the whole chain: login, enrollment "
              "token, CA pinning, enrollment, mTLS telemetry, revocation and audit tamper detection. The e2e "
              "workflow runs it nightly against the main branch of every repository.",
        packages=[
            P("multimate-deployment", "Docker Compose stack, hardened agent unit, lab and e2e test.", "24 KB",
              ["git clone https://github.com/M-ultimate/multimate-deployment",
               "cp compose/.env.example compose/.env"],
              ["docker-ce + docker-compose-plugin", "postgresql-client (lab)", "curl", "python3",
               "multimate-server and multimate-agent binaries (lab)"],
              [B("e2e.sh", "End-to-end test against a disposable local database.", [("./lab/e2e.sh", None)])],
              kind="source"),
        ],
    ),
}

for _name, _private in [("multimate-enterprise", "Enterprise Edition modules"),
                        ("multimate-enterprise-connectors", "Certified proprietary connectors"),
                        ("multimate-security-services", "Advanced SIEM, SOAR, PAM, HSM/KMS"),
                        ("multimate-release", "Assembly, signing, SBOM, channels")]:
    REPOS[_name] = dict(
        module=_name.replace("multimate-", "").upper(), public=False, lang=("Rust", "Go"), licence="Proprietary",
        status="private", tagline=_private, prompt="ls",
        about=f"{_private} of M-Ultimate Eye of God. Restricted to members of the {ORG} organisation; depends only "
              "on tagged releases of the public repositories and never copies their code.",
        packages=[P(_name, _private + ".", "not built yet",
                    [f"git clone https://github.com/{ORG}/{_name}   # organisation members only"],
                    ["multimate-contracts", "multimate-core"], kind="planned")],
    )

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


# ----------------------------------------------------------------------------- README (kali.org/tools layout)
def _esc(t: str) -> str:
    # shields.io: a single "-" separates fields; a literal dash is "--".
    return re.sub(r"(?<!-)-(?!-)", "--", t).replace(" ", "_").replace("|", "%7C")


def badge(label: str, msg: str, color: str, logo: str | None = None) -> str:
    q = f"https://img.shields.io/badge/{_esc(label)}-{_esc(msg)}-{color}?style=for-the-badge&labelColor=0a0e14"
    if logo:
        q += f"&logo={logo}&logoColor=white"
    return f'<img alt="{label}: {msg}" src="{q}">'


LOGOS = {"Rust": "rust", "Go": "go", "Python": "python", "TypeScript": "typescript", "React": "react",
         "C": "c", "Docker": "docker", "Markdown": "markdown", "WASM": "webassembly", "Bash": "gnubash"}


def anchor(text: str) -> str:
    return re.sub(r"[^a-z0-9 _-]", "", text.lower()).replace(" ", "-")


def readme(name: str, r: dict) -> str:
    accent = "00ff9c" if r["public"] else "ff3b5c"
    badges = [badge("status", r["status"], accent), badge("licence", r["licence"], "5fafff")]
    badges += [badge("lang", lang, "30363d", LOGOS.get(lang)) for lang in r["lang"]]
    if r["public"] and name != "multimate-console":
        wf = "e2e" if name == "multimate-deployment" else "ci"
        badges.append(f'<a href="{GH}/{name}/actions"><img alt="ci" src="https://img.shields.io/github/actions/'
                      f'workflow/status/{ORG}/{name}/{wf}.yml?branch=main&style=for-the-badge&labelColor=0a0e14&label=ci"></a>')
    o = ['<div align="center">', "",
         f'<img src=".github/assets/banner.svg" alt="M-Ultimate Eye of God — {r["module"]}" width="100%">', "",
         " ".join(badges), "", "</div>", "", f"# {name}", "", r["about"], ""]
    links = [f"[Homepage]({GH})", f"[Source Code Repository]({GH}/{name})"]
    if r["public"]:
        links += [f"[Documentation]({GH}/multimate-docs)", f"[Issues]({GH}/{name}/issues)",
                  f"[Edit this page]({GH}/multimate-docs/blob/main/tools/readme_kit.py)"]
    o += ["- " + " | ".join(links), ""]
    if not r["public"]:
        o += ["> [!CAUTION]", "> **Restricted repository.** Proprietary and confidential: never copy its content into a public repository.", ""]

    # Packages & Binaries index
    o += ["## Packages & Binaries", ""]
    for p in r["packages"]:
        o.append(f"- [{p['name']}](#{anchor(p['name'])})")
        for b in p["binaries"]:
            o.append(f"  - [{b['name']}](#{anchor(b['name'])}-1)" if b["name"] == p["name"] else f"  - [{b['name']}](#{anchor(b['name'])})")
    o += ["", "---", ""]

    for p in r["packages"]:
        kind = {"library": " `LIBRARY`", "source": " `SOURCE`", "planned": " `PLANNED`"}.get(p["kind"], "")
        o += [f"## {p['name']}", "", f"{p['desc']}{kind}", "",
              f"**Installed size:** `{p['size']}`  ", "**How to install:**", "", "```bash"] + p["install"] + ["```", "",
              "<details>", "<summary><b>Dependencies:</b></summary>", ""] + [f"- {d}" for d in p["deps"]] + ["", "</details>", ""]
        for b in p["binaries"]:
            o += [f"### {b['name']}", "", b["desc"], ""]
            for cmd, helpfile in b["helps"]:
                o += ["```console", f"root@kali:~# {cmd}"]
                if helpfile:
                    o += [H(helpfile)]
                o += ["```", ""]
            if b.get("example"):
                o += [f"#### {b['name']} Usage Example", "", "```console", H(b["example"]), "```", ""]
        o += ["---", ""]

    o += ["## Ecosystem", "", "| | repository | role |", "|---|---|---|"]
    for other in ORDER:
        x = REPOS[other]
        if not r["public"] or x["public"]:
            mark = "◀" if other == name else ("🟢" if x["public"] else "🔒")
            o.append(f"| {mark} | [`{other}`]({GH}/{other}) | {x['tagline']} |")
    o += ["", "## Responsible use", "", "> [!WARNING]",
          "> M-Ultimate Eye of God is a **governance and administration platform for infrastructure you own or are "
          "explicitly authorised to manage**. Discovery only targets declared ranges; every action is authenticated, "
          "approved and recorded in a hash-chained audit log. Using it against systems without authorisation is "
          "illegal and outside the scope of this project.", ""]
    if r["public"]:
        o += ["## Contributing", "", "```text",
              "[1] read CONTRIBUTING.md        [2] make check must pass",
              "[3] sign the CLA (bot asks)    [4] vulnerabilities → SECURITY.md, never public issues",
              "```", ""]
    o += ['<div align="center"><sub><code>M-ULTIMATE // EYE OF GOD</code> · '
          f'{r["licence"]} · <a href="{GH}">github.com/{ORG}</a></sub></div>', ""]
    return "\n".join(o)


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
