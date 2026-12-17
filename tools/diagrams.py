#!/usr/bin/env python3
"""Generates docs/architecture/*.drawio.svg. Run: python3 tools/diagrams.py"""
from pathlib import Path

from drawio import (ACCENT, ACCENT_FILL, EDGE, GREEN, GREEN_FILL, GREY_FILL, INK, ORANGE, ORANGE_FILL, QUIET,
                    RED, RED_FILL, Box, Diagram, Edge, Text)

OUT = Path(__file__).resolve().parents[1] / "architecture"


def components() -> Diagram:
    d = Diagram("components", 1100, 730, "M-Ultimate v0.1 — composants et flux")
    B, E = d.boxes.append, d.edges.append
    B(Box("console", 300, 60, 200, 56, "Console web", ["TypeScript · React · jalon M4"], dashed=True))
    B(Box("cli", 600, 60, 200, 56, "multimate CLI", ["Go · bibliothèque standard"]))
    B(Box("server", 40, 160, 1020, 230, "multimate-server · Rust · AGPL-3.0", container=True, stroke=ACCENT, fill=ACCENT_FILL))
    mods = [
        ("m-rest", "API REST", ["axum · :8080"], False), ("m-enr", "gRPC enrôlement", ["TLS serveur · :8444"], False),
        ("m-agt", "gRPC agents", ["mTLS · :8445"], False), ("m-rbac", "RBAC · sessions", ["7 rôles, argon2id"], False),
        ("m-pki", "PKI interne", ["ECDSA P-256, CRL"], False), ("m-audit", "Audit chaîné", ["SHA-256, ajout seul"], False),
        ("m-inv", "Inventaire", ["assets, topologie"], False), ("m-col", "Collecte", ["métriques, journaux"], False),
        ("m-act", "Actions approuvées", ["jalon M3"], True), ("m-plg", "Hôte de plugins", ["WASM · jalon M3"], True),
    ]
    for i, (bid, t, l, future) in enumerate(mods):
        B(Box(bid, 56 + (i % 5) * 200, 196 + (i // 5) * 94, 184, 72, t, l, dashed=future))
    B(Box("pg", 56, 450, 184, 60, "PostgreSQL 16", ["+ TimescaleDB"]))
    B(Box("cfg", 256, 450, 184, 60, "Dépôt de configs", ["SHA-256 · jalon M2"], dashed=True))
    B(Box("agent", 456, 450, 200, 60, "multimate-agent", ["Rust · Apache-2.0"], stroke=GREEN, fill=GREEN_FILL))
    B(Box("collector", 680, 450, 200, 60, "multimate-collector", ["Go · Apache-2.0"], stroke=GREEN, fill=GREEN_FILL))
    B(Box("plugins", 900, 450, 160, 60, "Plugins signés", ["WASM · ABI C"], stroke=ORANGE, fill=ORANGE_FILL))
    B(Box("hosts", 456, 570, 200, 56, "Serveurs et postes", ["Linux x86_64 · arm64"]))
    B(Box("devices", 680, 570, 200, 56, "Équipements réseau", ["routeurs, switches, pare-feu"]))
    B(Box("contracts", 40, 660, 1020, 44, "contracts/  —  Protobuf · OpenAPI 3.1 · JSON Schema · WIT · ABI C  :  source unique des types de tous les langages",
          fill=GREY_FILL, bold=False))
    E(Edge("e1", [(400, 116), (400, 160)]))
    E(Edge("e2", [(700, 116), (700, 160)], "REST · Bearer", (550, 142)))
    E(Edge("e3", [(148, 390), (148, 450)], "SQL", (172, 424)))
    E(Edge("e4", [(348, 390), (348, 450)], "fichiers", (382, 424)))
    E(Edge("e5", [(556, 450), (556, 390)], "gRPC mTLS", (604, 424)))
    E(Edge("e6", [(780, 450), (780, 390)], "gRPC mTLS", (828, 424)))
    E(Edge("e7", [(980, 390), (980, 450)], "charge", (1010, 424)))
    E(Edge("e8", [(556, 510), (556, 570)], "installé sur", (602, 544), dashed=True, arrow="none"))
    E(Edge("e9", [(780, 510), (780, 570)], "SNMPv3 · Syslog", (840, 544)))
    return d


def class_model() -> Diagram:
    d = Diagram("model", 1240, 830, "Modèle de données v0.1 (PostgreSQL)")
    B, E = d.boxes.append, d.edges.append

    def uml(bid, x, y, title, lines, **kw):
        h = 34 + len(lines) * 15 + 8
        B(Box(bid, x, y, 200, h, title, lines, uml=True, rounded=False, **kw))
        return h

    uml("org", 40, 70, "Organization", ["id: uuid", "name: text (unique)"])
    hs = uml("site", 280, 70, "Site", ["id: uuid", "org_id → Organization", "parent_id → Site ?", "name: text"])
    hu = uml("user", 520, 70, "AppUser", ["id: uuid", "username: text (unique)", "password_hash: argon2id", "totp_secret_enc: bytea ?", "disabled: bool"])
    uml("urole", 760, 70, "UserRole", ["user_id → AppUser", "role → Role", "site_id → Site ?"])
    uml("role", 1000, 70, "Role", ["name: text", "permissions: domaine.verbe", "owner = *"])

    ha = uml("asset", 520, 280, "Asset", ["id: uuid v7", "kind: asset_kind", "name, hostname", "criticality: 0..4",
                                           "lifecycle: discovered…retired", "source: agent|collector|manual",
                                           "attributes: jsonb", "owner_id → AppUser ?", "first_seen, last_seen"],
                stroke=ACCENT, fill=ACCENT_FILL)
    uml("ident", 280, 280, "AssetIdentifier", ["(kind, value) unique", "mac|serial|machine_id|sys_name"])
    uml("iface", 40, 380, "NetworkInterface", ["(asset_id, if_index)", "name, mac, speed_bps", "oper_up, vlan_id"])
    hr = uml("rel", 760, 280, "AssetRelation", ["src, dst → Asset", "kind: connected_to|runs_on|", "      depends_on"])
    hc = uml("cfg", 1000, 280, "ConfigSnapshot", ["asset_id → Asset", "sha256: blob", "method, taken_by", "changed: bool"])

    hg = uml("agent", 520, 600, "Agent", ["id: uuid (= CN du certificat)", "kind: agent|collector", "status: active|revoked",
                                          "cert_serial, cert_not_after", "last_heartbeat"], stroke=GREEN, fill=GREEN_FILL)
    ht = uml("token", 280, 600, "EnrollmentToken", ["token_hash: sha256", "component, site_id ?", "expires_at (≤ 24 h)", "used_at, used_by ?"])
    hv = uml("revoked", 40, 600, "RevokedCertificate", ["serial: text", "reason, revoked_at"])
    uml("action", 760, 600, "ActionRequest", ["action, params: jsonb", "justification", "status: pending…succeeded",
                                              "requested_by → AppUser", "approved_by ≠ requested_by"], stroke=ORANGE, fill=ORANGE_FILL)
    hl = uml("audit", 1000, 600, "AuditLog", ["seq: bigint", "ts, actor, action, target", "outcome, details: jsonb",
                                         "prev_hash, hash: sha256", "UPDATE/DELETE interdits"], stroke=RED, fill=RED_FILL)

    E(Edge("r1", [(240, 100), (280, 100)], "1   *", (260, 94), arrow="none"))
    E(Edge("r2", [(380, 70 + hs), (380, 250), (580, 250), (580, 280)], "site 0..1", (470, 244), arrow="none"))
    E(Edge("r3", [(660, 70 + hu), (660, 280)], "owner 0..1", (700, 266), arrow="none"))
    E(Edge("r4", [(720, 110), (760, 110)], "1   *", (740, 104), arrow="none"))
    E(Edge("r5", [(960, 110), (1000, 110)], "*   1", (980, 104), arrow="none"))
    E(Edge("r6", [(520, 314), (480, 314)], "1   *", (500, 308), arrow="none"))
    E(Edge("r7", [(240, 420), (520, 420)], "*   1", (380, 414), arrow="none"))
    E(Edge("r8", [(720, 320), (760, 320)], "2   *", (740, 314), arrow="none"))
    E(Edge("r9", [(720, 460), (1100, 460), (1100, 280 + hc)], "1   *  (historique)", (930, 454), arrow="none"))
    E(Edge("r10", [(600, 280 + ha), (600, 600)], "1   0..*", (640, 560), arrow="none"))
    E(Edge("r11", [(480, 640), (520, 640)], arrow="none"))
    E(Edge("r12", [(140, 600 + hv), (140, 800), (620, 800), (620, 600 + hg)], "cert_serial révoqué → refus à chaque requête", (380, 794), dashed=True, arrow="open"))
    E(Edge("r13", [(860, 600), (860, 540), (700, 540), (700, 280 + ha)], "cible", (780, 534), arrow="open"))
    d.texts.append(Text("note-audit", 1100, 600 + hl + 18, "hash = SHA-256(prev_hash ‖ entrée)", 11, color=QUIET, anchor="middle"))
    _ = (hr, ht)
    return d


def enrollment() -> Diagram:
    names = [("admin", "Administrateur"), ("cli", "multimate CLI"), ("rest", "Serveur · REST"),
             ("grpc", "Serveur · gRPC :8444"), ("db", "PostgreSQL"), ("agent", "multimate-agent")]
    xs = [90, 270, 450, 640, 830, 1010]
    d = Diagram("enrollment", 1100, 940, "Enrôlement d'un agent : jeton à usage unique, CA épinglée, CN imposé par le serveur")
    B, E = d.boxes.append, d.edges.append
    for (bid, label), x in zip(names, xs):
        if bid == "admin":
            B(Box(bid, x - 30, 52, 60, 66, label, shape="actor"))
        else:
            B(Box(bid, x - 80, 64, 160, 40, label, stroke=GREEN if bid == "agent" else (ACCENT if bid in ("rest", "grpc") else EDGE),
                  fill=GREEN_FILL if bid == "agent" else (ACCENT_FILL if bid in ("rest", "grpc") else "#ffffff")))
        E(Edge(f"life-{bid}", [(x, 122 if bid == "admin" else 104), (x, 790)], dashed=True, arrow="none", color="#cbd2d9"))
    X = dict(zip([n for n, _ in names], xs))
    msgs = [
        ("admin", "cli", "enroll-token create --component agent", False),
        ("cli", "rest", "POST /v1/enrollment-tokens (Bearer)", False),
        ("rest", "db", "INSERT token_hash, expire ≤ 24 h · audit", False),
        ("rest", "cli", "jeton (montré une fois) · CA PEM · empreinte", True),
        ("cli", "admin", "jeton + empreinte SHA-256 de la CA", True),
        ("admin", "agent", "jeton, ca-file, empreinte (hors bande)", False),
        ("agent", "agent", "SHA-256(CA) = empreinte ? sinon refus", False),
        ("agent", "agent", "génère clé P-256 locale + CSR", False),
        ("agent", "grpc", "Enroll(token, CSR, facts) · TLS, CA épinglée", False),
        ("grpc", "db", "SELECT token FOR UPDATE (non utilisé, non expiré)", False),
        ("grpc", "grpc", "signe le CSR · CN = agent-id du serveur", False),
        ("grpc", "db", "INSERT asset, agent · token utilisé · outbox · audit", False),
        ("grpc", "agent", "certificat 30 j + chaîne CA", True),
        ("agent", "agent", "clé 0600 · ensuite mTLS uniquement (:8445)", False),
    ]
    y = 150
    for i, (a, b, label, ret) in enumerate(msgs):
        if a == b:
            x = X[a]
            E(Edge(f"m{i}", [(x, y), (x + 40, y), (x + 40, y + 22), (x + 2, y + 22)], label,
                   (x - 130 if x > 900 else x + 150, y + 14), arrow="block"))
            y += 50
        else:
            E(Edge(f"m{i}", [(X[a], y), (X[b], y)], label, ((X[a] + X[b]) / 2, y - 7), dashed=ret, arrow="open" if ret else "block"))
            y += 44
    B(Box("alt", 600, 806, 470, 110, "", rounded=False, stroke=RED, fill="#ffffff", dashed=True))
    d.texts += [
        Text("alt-title", 612, 826, "alt : jeton invalide, déjà utilisé, expiré ou mauvais type", 12, True, RED),
        Text("alt-1", 612, 848, "→ MU-ENR-001, rien n'est créé", 11, color=INK),
        Text("alt-2", 612, 866, "→ audit « enrollment.enroll » outcome = denied, IP du pair", 11, color=INK),
        Text("alt-3", 612, 884, "CSR illisible → MU-ENR-002 · la transaction est annulée", 11, color=INK),
        Text("alt-4", 612, 902, "Le jeton brut n'est jamais écrit en base ni dans l'audit.", 11, color=QUIET),
    ]
    return d


def plugin_lifecycle() -> Diagram:
    d = Diagram("plugin-lifecycle", 1120, 540, "Cycle de vie d'un plugin : installé n'est pas activé")
    B, E = d.boxes.append, d.edges.append

    def st(bid, x, y, t, sub, **kw):
        B(Box(bid, x, y, 180, 56, t, [sub], **kw))

    st("discovered", 40, 120, "DISCOVERED", "registre ou fichier")
    st("verified", 250, 120, "VERIFIED", "signature + SHA-256")
    st("compat", 460, 120, "COMPATIBLE", "core, runtime, édition")
    st("approved", 670, 120, "APPROVED", "permissions accordées")
    st("installed", 670, 280, "INSTALLED", "à côté de l'ancienne")
    st("configured", 460, 280, "CONFIGURED", "schéma validé")
    st("activated", 250, 280, "ACTIVATED", "sandbox démarrée")
    st("running", 40, 280, "RUNNING", "health() surveillé", stroke=GREEN, fill=GREEN_FILL)
    st("disabled", 40, 440, "DISABLED", "arrêté, conservé", stroke=ORANGE, fill=ORANGE_FILL)
    st("uninstalled", 250, 440, "UNINSTALLED", "configuration exportée")
    st("rejected", 900, 200, "REJECTED", "audité, rien installé", stroke=RED, fill=RED_FILL)

    E(Edge("t1", [(220, 148), (250, 148)]))
    E(Edge("t2", [(430, 148), (460, 148)]))
    E(Edge("t3", [(640, 148), (670, 148)]))
    E(Edge("t4", [(760, 176), (760, 280)], "installer", (796, 232)))
    E(Edge("t5", [(670, 308), (640, 308)]))
    E(Edge("t6", [(460, 308), (430, 308)]))
    E(Edge("t7", [(250, 308), (220, 308)]))
    E(Edge("t8", [(100, 336), (100, 440)], "santé en échec ou désactivation", (200, 392)))
    E(Edge("t9", [(220, 468), (250, 468)]))
    E(Edge("t10", [(180, 440), (180, 400), (320, 400), (320, 336)], "réactiver", (360, 396)))
    E(Edge("f1", [(130, 120), (130, 70), (1010, 70), (1010, 200)], "signature invalide · MU-PLG-002", (560, 64), color=RED))
    E(Edge("f2", [(340, 120), (340, 90), (990, 90), (990, 200)], "incompatible · MU-PLG-003 / MU-PLG-004", (660, 84), color=RED))
    E(Edge("f3", [(850, 148), (960, 148), (960, 200)], "refus", (905, 142), color=RED))
    B(Box("note", 520, 400, 560, 110, "", rounded=True, fill=GREY_FILL))
    d.texts += [
        Text("n1", 536, 426, "Mise à jour : la nouvelle version s'installe à côté de l'active,", 12),
        Text("n2", 536, 446, "migre sa configuration, passe les tests de santé, puis bascule.", 12),
        Text("n3", 536, 466, "Échec à n'importe quelle étape → rollback vers la version précédente.", 12),
        Text("n4", 536, 490, "v0.1 : seuls les plugins WASM sans réseau ni fichiers sont chargeables.", 11, color=QUIET),
    ]
    return d


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for fn, name in [(components, "01-composants"), (class_model, "02-modele-donnees"),
                     (enrollment, "03-sequence-enrolement"), (plugin_lifecycle, "04-cycle-vie-plugin")]:
        p = OUT / f"{name}.drawio.svg"
        fn().write(p)
        print("wrote", p.relative_to(OUT.parents[1]))
