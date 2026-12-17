# M-Ultimate Eye of God — Spécification v0.1

16 décembre 2026 · source éditable : document Claude « M-Ultimate — Spécification v0.1 »

## Objet du document

La v0.1 de M-Ultimate est une plateforme auto-hébergée qui enrôle des agents en mTLS, inventorie des machines et des équipements réseau autorisés, collecte leurs métriques et journaux, dessine une topologie 2D, sauvegarde et compare des configurations, et audite chaque action derrière un RBAC. Tout le reste de la vision attend la v0.2 et au-delà.

Ce document est la référence d’implémentation. Il consolide six sources : la vision étendue v1.0, la vision V2 (dont la section 73), l’architecture par plugins, le plan des deux éditions et l’organisation des dépôts. En cas de conflit, ce document l’emporte pour la v0.1 ; les sources restent la cible à long terme.

Nom de produit : **M-Ultimate**. Nom complet : M-Ultimate Eye of God (abrégé M-Ultimate EOG), retenu le 17 décembre 2026 pour le public comme pour l’interne ; il remplace le nom de travail M-Connect.

## Périmètre v0.1

La v0.1 couvre les critères d’acceptation 1 à 10 et 14 de l’édition Standard. Elle ne modifie l’infrastructure que par des actions prédéfinies, sans terminal libre.

| Domaine | Inclus en v0.1 | Reporté |
| --- | --- | --- |
| Agent | Linux x86\_64/arm64, enrôlement par jeton à usage unique, heartbeat, métriques CPU/mémoire/disque/réseau, processus, services systemd, journaux | Windows (v0.2), macOS, Edge, mobiles |
| Inventaire | Asset, propriétaire, localisation, criticité, relations, recherche | CMDB fédérée, licences, fournisseurs |
| Réseau | SNMPv3 (lecture), Syslog, LLDP, sauvegarde de config par SSH, diff | NETCONF/RESTCONF, écriture de config, flux NetFlow/IPFIX |
| Topologie | Graphe 2D déduit de LLDP et des agents | 3D, Digital Twin, simulation |
| Actions | Catalogue prédéfini : redémarrer un service, collecter des diagnostics, sauvegarder une config | Commandes paramétrées, terminal contrôlé, isolation |
| Sécurité | PKI interne, mTLS, RBAC, MFA TOTP, audit chaîné, secrets chiffrés | PAM, JIT, HSM/KMS, Zero Trust continu |
| Opérations | Alertes à seuil, incidents simples | SIEM, SOAR, ITSM complet, SLA |
| Plugins | Manifeste, signature, chargement WASM lecture seule | Marketplace, registres privés, certification |
| Mises à jour | Releases versionnées, rollback manuel | A/B atomique, canary, canaux LTS |
| Données | Export JSON complet | Migration Standard → Enterprise |

Hors périmètre de toutes les versions : toute découverte ou action sur des ressources que l’organisation n’administre pas. La découverte réseau ne scanne que les plages déclarées par un administrateur, et chaque plage déclarée est auditée.

## Répartition des langages

Chaque langage tient un processus ou une bibliothèque dont il est le meilleur choix, et ne parle aux autres qu’à travers un contrat versionné de `contracts/`. Aucun composant n’importe le code source d’un autre langage.

| Langage | Composants | Pourquoi ce langage |
| --- | --- | --- |
| Rust | `multimate-server` (Control Plane), `multimate-agent`, hôte de plugins WASM, PKI et audit | Sûreté mémoire sur le code le plus exposé, binaire statique sans runtime pour l’agent, wasmtime natif, tokio/axum/tonic |
| Go | `multimate-collector` (SNMP, Syslog, LLDP, sauvegarde SSH), `multimate` (CLI) | Bibliothèques réseau matures (gosnmp, x/crypto/ssh, gNMI), compilation croisée triviale, cobra pour la CLI |
| Python | SDK de plugins Python, simulateur d’équipements pour les tests, outils d’analyse et de rapports | Écosystème data/ML pour les phases intelligence, prototypage rapide, snmpsim pour le laboratoire |
| C | En-tête ABI `multimate_plugin.h` pour les extensions natives ; sondes eBPF (v0.2) | Seul langage accepté par le vérificateur eBPF ; ABI C = interface stable entre tous les langages |
| TypeScript | Console web (React, Vite), SDK TypeScript | Imposé par le navigateur ; types générés depuis OpenAPI |

Règles de frontière :

1. Les schémas Protobuf et OpenAPI de `contracts/` sont la seule source des types ; le code de chaque langage est généré par `buf generate` et jamais écrit à la main.
2. Agent ↔ serveur et collecteur ↔ serveur passent par gRPC sur mTLS. Console et CLI ↔ serveur passent par l’API REST.
3. Les plugins passent par l’interface WASM (WIT) ou, exceptionnellement, l’ABI C.
4. Un cinquième langage n’entre qu’avec un ADR qui montre qu’aucun des cinq ne convient.

Coût assumé : quatre chaînes de build et quatre jeux d’outils de lint en CI. Un `make check` identique dans chaque dépôt et `buf` le contiennent.

## Architecture v0.1

La v0.1 tient en un serveur Rust (monolithe modulaire) et deux processus de collecte. Console et CLI passent par REST ; agents et collecteur passent par gRPC en mTLS et ne reçoivent que des actions approuvées.

```text
        Console web (TS)          multimate CLI (Go)
                 \                    /
                  └──── REST/OpenAPI ─┘
                            │
┌───────────────────────────▼──────────────────────────────┐
│ multimate-server · Rust · Control Plane                    │
│  API REST/gRPC · RBAC/MFA · PKI/mTLS · Audit chaîné       │
│  Inventaire · Collecte · Actions · Hôte de plugins (WASM) │
└───────┬──────────────┬───────────────▲──────────▲─────────┘
        │ SQL          │ fichiers      │ gRPC     │ gRPC
        ▼              ▼               │ mTLS     │ mTLS
  PostgreSQL 16   Dépôt de configs  multimate-  multimate-collector (Go)
  + TimescaleDB   (SHA-256)         agent      │ SNMPv3, Syslog, SSH
                                    (Rust)     ▼
                                    │       Équipements réseau
                                    └─ installé sur serveurs et postes Linux
```

Les plans de la vision cible (Governance, Intelligence, Operations, Control, Data) existent déjà sous forme de modules dans le serveur ; ils deviendront des services séparés seulement si la charge ou l’isolation l’exige.

## Modèle de données v0.1

Une seule base PostgreSQL 16 porte tout en v0.1, avec l’extension TimescaleDB pour les métriques et journaux. Le graphe tient dans `asset_relation` et se parcourt en CTE récursives ; un moteur de graphe dédié attend le Digital Twin. Les sauvegardes de configuration sont des fichiers adressés par leur SHA-256 sur disque.

| Table | Rôle | Colonnes clés |
| --- | --- | --- |
| `organization`, `site` | Locataire et arborescence de lieux | `site.parent_id` |
| `app_user`, `role`, `role_permission`, `user_role` | RBAC avec portée par site | `password_hash` (argon2id), `totp_secret_enc`, `user_role.site_id` nullable |
| `asset` | Toute ressource gouvernable | `kind`, `name`, `site_id`, `owner_id`, `criticality` 0–4, `lifecycle`, `source`, `attributes` jsonb, `first_seen`, `last_seen` |
| `asset_identifier` | Dédoublonnage | (`kind`, `value`) unique : mac, serial, machine\_id, sysName |
| `asset_relation` | Arêtes du graphe | `src`, `dst`, `kind` (connected\_to, runs\_on, depends\_on), `source`, `observed_at` |
| `network_interface` | Ports et interfaces | `asset_id`, `if_index`, `name`, `mac`, `speed_bps`, `oper_up`, `vlan_id` |
| `agent`, `enrollment_token` | Cycle de vie des agents | `cert_serial`, `cert_not_after`, `last_heartbeat` ; jeton stocké en hash, `expires_at`, `used_at` |
| `metric` (hypertable) | Séries temporelles | `time`, `asset_id`, `name`, `labels` jsonb, `value` |
| `log_event` (hypertable) | Syslog et journaux d’agents | `time`, `asset_id`, `severity`, `message`, `attrs` |
| `config_snapshot` | Sauvegardes de configuration | `asset_id`, `taken_at`, `sha256`, `method`, `taken_by` |
| `alert_rule`, `alert`, `incident`, `incident_alert` | Alertes à seuil et incidents | `alert.state`, `incident.severity`, `incident.status` |
| `action_request` | Actions prédéfinies demandées | `action`, `target_asset`, `params` jsonb, `justification`, `status`, `requested_by`, `result` |
| `plugin_install` | Plugins installés | `plugin_id`, `version`, `sha256`, `state`, `granted_permissions` |
| `audit_log` | Journal d’audit chaîné | `seq`, `ts`, `actor`, `action`, `target`, `outcome`, `details`, `prev_hash`, `hash` |
| `outbox` | Événements à publier | `topic`, `payload`, `published_at` |

Règles : identifiants UUIDv7 ; aucune suppression physique d’un `asset` (passage en `lifecycle = retired`) ; `audit_log` est en ajout seul, le rôle applicatif n’a ni `UPDATE` ni `DELETE` dessus ; migrations versionnées et non destructives par défaut.

## Contrats

`contracts/` est versionné en SemVer et publié avant tout composant qui l’utilise. `buf breaking` bloque en CI tout changement incompatible sans nouvelle version majeure de paquet (`multimate.agent.v1` → `v2`).

| Contrat | Format | Contenu v0.1 |
| --- | --- | --- |
| `proto/multimate/enrollment/v1` | Protobuf, gRPC | `Enroll(token, csr, facts) → certificat + chaîne CA`, `Renew(csr)` |
| `proto/multimate/agent/v1` | Protobuf, gRPC | `Heartbeat`, `ReportInventory`, flux `PushMetrics` et `PushLogs`, flux serveur `Commands` (actions approuvées), `ReportActionResult` |
| `proto/multimate/collector/v1` | Protobuf, gRPC | `RegisterTargets`, `ReportDevices`, `ReportInterfaces`, `ReportNeighbors`, `ReportConfig` |
| `proto/multimate/events/v1` | Protobuf | Enveloppe `Event{id, type, source, time, subject, data}` alignée sur CloudEvents ; types `asset.discovered`, `asset.updated`, `agent.enrolled`, `config.changed`, `alert.opened`, `action.completed` |
| `openapi/multimate.v1.yaml` | OpenAPI 3.1 | Ressources `/assets`, `/agents`, `/enrollment-tokens`, `/topology`, `/configs`, `/alerts`, `/incidents`, `/actions`, `/plugins`, `/audit`, `/auth` |
| `schemas/plugin-manifest.v1.json` | JSON Schema | Manifeste du document d’architecture plugins, section 5 |
| `wit/multimate-plugin.wit` | WIT (WASM Component Model) | Monde `plugin` : `describe`, `health`, `on-event` ; imports `log`, `asset-read` |
| `include/multimate_plugin.h` | C ABI | Point d’entrée natif `multimate_plugin_init` + table de fonctions versionnée |
| `errors/codes.yaml` | YAML | Codes stables `MU-<domaine>-<n>` avec statut HTTP et code gRPC |
| `capabilities/capabilities.yaml` | YAML | Liste des capacités (`asset.basic`, `network.snmp`…) avec édition requise |

Toute opération REST qui modifie un état accepte un en-tête `Idempotency-Key`. Les listes paginent par curseur. Chaque action du catalogue déclare sa permission, ses préconditions, son délai, son événement de résultat et sa réversibilité.

## Sécurité v0.1

M-Ultimate est traité comme le système le plus sensible du réseau : une compromission du serveur donne la main sur tout ce qu’il administre. La v0.1 applique donc dès le départ mTLS partout, moindre privilège, audit chaîné et aucune commande arbitraire.

**PKI interne.** Clés ECDSA P-256. Le squelette (M1) utilise une CA unique détenue par le serveur ; le jalon M3 la sépare en une racine hors ligne (clé chiffrée, exportée à l’installation) et une CA intermédiaire en ligne. Certificats agents et collecteurs : 30 jours, renouvelés automatiquement à mi-vie. Le serveur tient une liste de révocation consultée à chaque requête mTLS.

**Enrôlement d’un agent.**

1. Un administrateur crée un jeton d’enrôlement : 32 octets aléatoires, usage unique, expiration 24 h, rattaché à un site. Seul son hash est stocké.
2. L’agent génère sa paire de clés localement ; la clé privée ne quitte jamais la machine (fichier 0600, TPM en v0.2).
3. L’agent appelle `Enroll` en TLS serveur seul, en épinglant l’empreinte de la CA fournie avec le jeton.
4. Le serveur vérifie le jeton, le consomme, crée l’asset et l’agent, signe le CSR avec `CN = agent-id` et renvoie la chaîne.
5. Toutes les connexions suivantes sont en mTLS ; l’identité de l’agent vient du certificat, jamais d’un champ du message.

**Utilisateurs.** Mots de passe argon2id, MFA TOTP obligatoire pour les rôles qui ont une permission d’écriture, sessions de 8 h avec cookie `HttpOnly`/`Secure`/`SameSite=Strict`, jetons d’API à portée et durée limitées.

**RBAC.** Rôles livrés : `viewer`, `operator`, `network-admin`, `system-admin`, `security-admin`, `auditor`, `owner`. Permissions de forme `domaine.verbe` (`asset.read`, `action.request`, `action.approve`, `audit.read`…). Un demandeur ne peut pas approuver sa propre action.

**Audit chaîné.** Chaque entrée stocke `hash = SHA-256(prev_hash ‖ entrée canonique)`. Une commande `multimate audit verify` recalcule la chaîne ; le dernier hash est exporté périodiquement hors du serveur pour détecter une réécriture complète.

**Agent.** Exécute uniquement les actions du catalogue signé, avec des paramètres validés par schéma. Pas de shell, pas de `exec` de chaîne libre. Service systemd avec `NoNewPrivileges`, `ProtectSystem=strict` et capacités Linux minimales.

**Plugins.** Signature Ed25519 vérifiée avant installation ; en v0.1, seuls les plugins WASM sans réseau ni système de fichiers sont chargeables.

## Organisation des dépôts

Le code vit dans 14 dépôts de l'organisation [M-ultimate](https://github.com/orgs/M-ultimate) : 10 publics et 4 privés. Le privé dépend du public, jamais l'inverse ; détail et justification dans l'[ADR 0003](../adr/0003-multi-repositories.md).

| Dépôt | Visibilité | Contenu | Dépend de |
| --- | --- | --- | --- |
| `multimate-contracts` | Public | Protobuf, OpenAPI, JSON Schema, WIT, ABI C, codes d'erreur, capacités ; crate Rust et stubs Go | — |
| `multimate-core` | Public | `multimate-server`, crates `multimate-pki` et `multimate-audit` | contracts |
| `multimate-agent` | Public | Agent Linux | contracts, core |
| `multimate-collector` | Public | Collecteur SNMPv3, Syslog, LLDP | contracts |
| `multimate-console` | Public | Console web (M4) | contracts |
| `multimate-cli` | Public | CLI `multimate` | contracts |
| `multimate-plugin-sdk` | Public | Outils de plugins (Python, puis Rust et TypeScript) | contracts |
| `multimate-plugins-community` | Public | Plugins communautaires et exemples | contracts, plugin-sdk |
| `multimate-docs` | Public | Spécification, ADR, diagrammes, statut | — |
| `multimate-deployment` | Public | Compose, systemd, laboratoire, test de bout en bout | images et binaires publics |
| `multimate-enterprise` | Privé | Modules Enterprise, documents de vision internes | dépôts publics |
| `multimate-enterprise-connectors` | Privé | Connecteurs propriétaires certifiés | contracts, plugin-sdk |
| `multimate-security-services` | Privé | SIEM/SOAR avancés, PAM, HSM/KMS | contracts, core |
| `multimate-release` | Privé | Assemblage, signature, SBOM, canaux, matrice de compatibilité | tous |

Règles :

1. Un changement de contrat arrive d'abord dans `multimate-contracts`, reçoit un tag, puis les consommateurs montent de version.
2. Pendant le développement de la v0.1, les dépendances entre dépôts suivent `main` ; à partir de la première release, elles visent des tags listés dans la matrice de `multimate-release`.
3. Les modules Enterprise s'ajoutent comme plugins ou services qui consomment les contrats, jamais comme des `if edition == enterprise` dans le cœur.
4. Commits sous l'identité du mainteneur ; CLA, modèle de PR, SECURITY et CONTRIBUTING identiques dans chaque dépôt public.
5. Licences proposées : Apache-2.0 pour contracts, crates partagées, agent, collector, cli, plugin-sdk, plugins, docs et deployment ; AGPL-3.0 pour `multimate-server` et la console. À valider juridiquement.

## Critères d’acceptation et jalons

La v0.1 est publiable quand les douze tests ci-dessous passent en CI sur le laboratoire de référence : 1 serveur, 50 agents en conteneurs, 20 équipements SNMP simulés. Les cibles chiffrées sont des objectifs de conception, à revoir après le premier test de charge.

| # | Critère | Cible mesurable |
| --- | --- | --- |
| 1 | Installation reproductible | `docker compose up` sur une VM vierge → console accessible en moins de 10 min |
| 2 | Enrôlement sécurisé | Jeton valide → agent en ligne en moins de 30 s ; jeton réutilisé ou expiré → refus audité |
| 3 | Inventaire | 100 % des agents et des 20 équipements simulés présents, sans doublon |
| 4 | Métriques et journaux | Une métrique visible moins de 15 s après sa collecte ; Syslog ingéré à 1 000 messages/s |
| 5 | Topologie | Graphe LLDP du labo identique à la topologie déclarée du simulateur |
| 6 | RBAC | Chaque route REST testée avec chaque rôle ; aucune action d’écriture possible en `viewer` |
| 7 | Audit | `multimate audit verify` détecte toute ligne modifiée ou supprimée |
| 8 | Configuration | Sauvegarde, diff et restauration d’une configuration d’équipement simulé |
| 9 | Actions | Une action demandée, approuvée par un tiers, exécutée et auditée de bout en bout |
| 10 | Révocation | Certificat d’agent révoqué → connexion refusée en moins de 60 s |
| 11 | Incidents | Une alerte à seuil ouvre un incident suivi jusqu’à sa clôture |
| 12 | Export | Export JSON complet, réimportable dans une instance vierge |

Jalons, dans l’ordre :

1. **M0 — Contrats** : `contracts/` compile en Rust, Go, Python et TypeScript ; CI verte.
2. **M1 — Squelette** : serveur, agent et collecteur démarrent ; enrôlement mTLS de bout en bout (critère 2).
3. **M2 — Inventaire et collecte** : critères 3, 4 et 5.
4. **M3 — Gouvernance** : RBAC, MFA, audit chaîné, actions approuvées (critères 6, 7, 9, 10).
5. **M4 — Console** : inventaire, topologie, configs, incidents (critères 8, 11).
6. **M5 — Release v0.1** : packaging, documentation, export, test de charge (critères 1, 12).

## Décisions ouvertes et risques

- [x] **Nom public.** « Eye of God » associé à la cartographie « qui fait quoi » évoque la surveillance de personnes ; c’est un frein pour les DPO et les achats. Décidé le 17 décembre 2026 : « M-Ultimate Eye of God » est conservé en public ; la documentation insiste sur le périmètre « ressources autorisées uniquement ».
- [x] **Licences.** Valider le couple Apache-2.0 / AGPL-3.0 avec un juriste avant la première publication.
- [x] **Organisation GitHub.** Décidé le 17 décembre 2026 : organisation [M-ultimate](https://github.com/orgs/M-ultimate), 14 dépôts séparés (voir Organisation des dépôts).
- [x] **Bus d’événements.** Table `outbox` + canaux en mémoire en v0.1 ; NATS JetStream proposé quand un second processus serveur apparaît.
- [x] **TimescaleDB.** Sa licence TSL couvre certaines fonctions (compression) ; vérifier qu’on n’utilise que la partie Apache-2.0, sinon partitionnement PostgreSQL natif.

| Risque | Impact | Parade |
| --- | --- | --- |
| Périmètre qui dérive vers les 53 modules | Rien n’est jamais publiable | Toute fonction hors du tableau de périmètre attend la v0.2, sans exception |
| Cinq langages pour un mainteneur | Lenteur, CI fragile | Contrats générés, un `Makefile` racine, Python et C limités à leurs rôles |
| Serveur compromis = réseau compromis | Critique | Pas de commande libre, actions signées, approbation par un tiers, audit chaîné exporté |
| Détournement en outil de surveillance des personnes | Juridique et réputation | Cartographie d’activité absente en v0.1 ; plus tard, pseudonymisation et audit des consultations (V2, § 73.8) |
