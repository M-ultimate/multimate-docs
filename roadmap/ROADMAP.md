# M-Ultimate Eye of God — Roadmap 2027

Du 2027-01-04 au 2027-12-17 · 6 releases · 82 tâches · 493 jours-personne · hypothèse : 3 personnes à temps plein (1 lead + 2 développeurs) ; voir la section Capacité.

Chaque tâche est une issue dans son dépôt, rattachée au milestone de sa release et au projet [M-Ultimate Eye of God — Roadmap 2027](https://github.com/orgs/M-ultimate/projects). Source unique : [`roadmap-2027.yaml`](roadmap-2027.yaml).

| Release | Période | Phase | Tâches | jp |
|---|---|---|---|---|
| **v0.1 — Fondation** | 2027-01-04 → 2027-02-26 | A + B (début) — Phase 1 Administration | 14 | 59 |
| **v0.2 — Administration** | 2027-03-01 → 2027-04-30 | B — Phase 1 Administration complète | 17 | 95 |
| **v0.3 — Opérations** | 2027-05-03 → 2027-06-30 | B (fin) + Phase 2 Opérations + début Phase 3 Sécurité | 14 | 83 |
| **v0.4 — Sécurité & Enterprise Foundation** | 2027-07-01 → 2027-08-31 | Phase 3 Sécurité + C Enterprise Foundation | 13 | 100 |
| **v0.5 — Gouvernance & Opérations Enterprise** | 2027-09-01 → 2027-10-29 | Phase 4 Gouvernance + D Enterprise Operations | 12 | 91 |
| **v1.0 — GA** | 2027-11-01 → 2027-12-17 | E Enterprise Intelligence (aperçu) + durcissement et mise en production | 12 | 65 |

## v0.1 — Fondation

**2027-01-04 → 2027-02-26** · A + B (début) — Phase 1 Administration

Terminer la v0.1 de la spec : les 12 critères d'acceptation passent en CI sur le laboratoire de référence.

**Critères de sortie**

- Les 12 critères d'acceptation de la spec v0.1 passent dans le workflow e2e
- Installation Compose testée sur une VM Ubuntu vierge en moins de 10 minutes
- Tags v0.1.0 posés sur tous les dépôts publics et matrice de compatibilité à jour

| id | dépôt | tâche | type | édition | jp |
|---|---|---|---|---|---|
| R1-01 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Implémenter CollectorService côté serveur | feature | standard | 6 |
| R1-02 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | API REST de déclaration des cibles réseau | feature | standard | 3 |
| R1-03 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Topologie : voisins LLDP vers asset_relation | feature | standard | 4 |
| R1-04 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Sauvegarde et diff des configurations réseau | feature | standard | 5 |
| R1-05 | [`multimate-collector`](https://github.com/M-ultimate/multimate-collector) | Sauvegarde de configuration par SSH | feature | standard | 4 |
| R1-06 | [`multimate-deployment`](https://github.com/M-ultimate/multimate-deployment) | Simulateur SNMP et LLDP dans le laboratoire | test | standard | 4 |
| R1-07 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Règles d'alerte à seuil et incidents simples | feature | standard | 4 |
| R1-08 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Test RBAC de chaque route avec chaque rôle | test | standard | 3 |
| R1-09 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Export JSON complet et réimport | feature | standard | 3 |
| R1-10 | [`multimate-console`](https://github.com/M-ultimate/multimate-console) | Console v0.1 : inventaire, agents, topologie 2D, configs, incidents, audit | feature | standard | 12 |
| R1-11 | [`multimate-deployment`](https://github.com/M-ultimate/multimate-deployment) | Installation Compose validée sur VM vierge | infra | standard | 3 |
| R1-12 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Test de charge du laboratoire de référence | test | standard | 3 |
| R1-13 | [`multimate-release`](https://github.com/M-ultimate/multimate-release) | Première release v0.1.0 et matrice de compatibilité | infra | standard | 2 |
| R1-14 | [`multimate-docs`](https://github.com/M-ultimate/multimate-docs) | Guide d'installation et d'administration v0.1 | docs | standard | 3 |

## v0.2 — Administration

**2027-03-01 → 2027-04-30** · B — Phase 1 Administration complète

Administrer réellement un parc mixte Linux/Windows et ses équipements réseau, sans terminal libre.

**Critères de sortie**

- Agent Windows enrôlé et supervisé dans le laboratoire
- Une dérive de configuration est détectée, corrigée après approbation et peut être annulée
- Une action paramétrée (ex. créer un VLAN) passe demande → approbation → exécution → vérification

| id | dépôt | tâche | type | édition | jp |
|---|---|---|---|---|---|
| R2-01 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | MFA TOTP obligatoire pour les rôles d'écriture | security | standard | 4 |
| R2-02 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Rôles limités par site | security | standard | 3 |
| R2-03 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Séparer CA racine hors ligne et CA intermédiaire | security | standard | 4 |
| R2-04 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Chiffrer la clé de CA et les secrets au repos | security | standard | 3 |
| R2-05 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Catalogue d'actions signées et workflow d'approbation | feature | standard | 6 |
| R2-06 | [`multimate-agent`](https://github.com/M-ultimate/multimate-agent) | Exécution des actions approuvées par l'agent | feature | standard | 5 |
| R2-07 | [`multimate-agent`](https://github.com/M-ultimate/multimate-agent) | Agent Windows | feature | standard | 12 |
| R2-08 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Configuration déclarative : état souhaité, dérive, rollback | feature | standard | 8 |
| R2-09 | [`multimate-collector`](https://github.com/M-ultimate/multimate-collector) | NETCONF et RESTCONF en lecture | feature | standard | 6 |
| R2-10 | [`multimate-collector`](https://github.com/M-ultimate/multimate-collector) | Actions réseau paramétrées (VLAN, port en maintenance) | feature | standard | 5 |
| R2-11 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | CMDB complète : propriétaires, localisations, cycle de vie, criticité | feature | standard | 6 |
| R2-12 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Fenêtres de maintenance et demandes de changement simples | feature | standard | 4 |
| R2-13 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Hôte de plugins WASM (wasmtime) | feature | standard | 6 |
| R2-14 | [`multimate-plugin-sdk`](https://github.com/M-ultimate/multimate-plugin-sdk) | SDK Rust pour plugins WASM | feature | standard | 5 |
| R2-15 | [`multimate-console`](https://github.com/M-ultimate/multimate-console) | Console v0.2 : actions, approbations, dérive, CMDB, MFA | feature | standard | 10 |
| R2-16 | [`multimate-deployment`](https://github.com/M-ultimate/multimate-deployment) | Chart Helm et déploiement Kubernetes Standard | infra | standard | 5 |
| R2-17 | [`multimate-cli`](https://github.com/M-ultimate/multimate-cli) | CLI : actions, approbations, configs, cibles réseau | feature | standard | 3 |

## v0.3 — Opérations

**2027-05-03 → 2027-06-30** · B (fin) + Phase 2 Opérations + début Phase 3 Sécurité

Exploiter au quotidien : ITSM intégré, vulnérabilités, SIEM de base, isolation contrôlée. Première release Standard complète.

**Critères de sortie**

- Un incident est relié à ses alertes, ses actifs, ses changements et son post-mortem
- Les vulnérabilités connues d'un parc de 50 machines sont listées et priorisées
- Un poste compromis simulé est isolé (VLAN de quarantaine) après approbation, puis réintégré

| id | dépôt | tâche | type | édition | jp |
|---|---|---|---|---|---|
| R3-01 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | ITSM : incidents, problèmes, erreurs connues, changements, SLA | feature | standard | 8 |
| R3-02 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Catalogue de services et dépendances métier | feature | standard | 5 |
| R3-03 | [`multimate-agent`](https://github.com/M-ultimate/multimate-agent) | Inventaire logiciel et état de sécurité des endpoints | feature | standard | 5 |
| R3-04 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Vulnérabilités : correspondance CVE et priorisation | feature | standard | 7 |
| R3-05 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Suivi des correctifs et rapports de remédiation | feature | standard | 5 |
| R3-06 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | SIEM de base : normalisation, règles, corrélation | feature | standard | 8 |
| R3-07 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Isolation contrôlée de comptes et d'endpoints | feature | standard | 5 |
| R3-08 | [`multimate-agent`](https://github.com/M-ultimate/multimate-agent) | Intégrité des fichiers et détection d'exécutions inhabituelles | feature | standard | 4 |
| R3-09 | [`multimate-plugin-sdk`](https://github.com/M-ultimate/multimate-plugin-sdk) | Registre de plugins Standard (téléchargement signé) | feature | standard | 4 |
| R3-10 | [`multimate-plugins-community`](https://github.com/M-ultimate/multimate-plugins-community) | Premiers plugins communautaires : generic-snmp, ssh-linux, syslog, ticketing webhook | feature | standard | 6 |
| R3-11 | [`multimate-console`](https://github.com/M-ultimate/multimate-console) | Console v0.3 : ITSM, vulnérabilités, SIEM, isolation | feature | standard | 10 |
| R3-12 | [`multimate-console`](https://github.com/M-ultimate/multimate-console) | Visualisation 3D de base | feature | standard | 8 |
| R3-13 | [`multimate-docs`](https://github.com/M-ultimate/multimate-docs) | Documentation Standard complète (exploitation, sécurité, plugins) | docs | standard | 4 |
| R3-14 | [`multimate-release`](https://github.com/M-ultimate/multimate-release) | Chaîne de release : signature, SBOM, canaux stable et beta | infra | standard | 4 |

## v0.4 — Sécurité & Enterprise Foundation

**2027-07-01 → 2027-08-31** · Phase 3 Sécurité + C Enterprise Foundation

Ouvrir l'édition Enterprise : haute disponibilité, multi-tenant, PAM, Zero Trust, SOAR, premiers connecteurs certifiés.

**Critères de sortie**

- Perte d'un nœud du Control Plane sans interruption (HA Enterprise)
- Une session privilégiée juste-à-temps est approuvée, enregistrée et expirée
- Un playbook SOAR isole un poste sur détection, avec approbation et rollback

| id | dépôt | tâche | type | édition | jp |
|---|---|---|---|---|---|
| R4-01 | [`multimate-enterprise`](https://github.com/M-ultimate/multimate-enterprise) | Haute disponibilité du Control Plane | feature | enterprise | 12 |
| R4-02 | [`multimate-enterprise`](https://github.com/M-ultimate/multimate-enterprise) | Multi-tenant | feature | enterprise | 8 |
| R4-03 | [`multimate-security-services`](https://github.com/M-ultimate/multimate-security-services) | PAM : accès juste-à-temps, Secure Access Gateway, enregistrement de session | security | enterprise | 12 |
| R4-04 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Moteur Zero Trust : PDP/PEP et évaluation continue | security | standard | 8 |
| R4-05 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | SOAR de base : playbooks, étapes, approbations, rollback | feature | standard | 8 |
| R4-06 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Coffre de secrets et rotation | security | standard | 5 |
| R4-07 | [`multimate-enterprise`](https://github.com/M-ultimate/multimate-enterprise) | Sauvegarde et reprise de la plateforme (RPO/RTO) | feature | enterprise | 6 |
| R4-08 | [`multimate-enterprise-connectors`](https://github.com/M-ultimate/multimate-enterprise-connectors) | Premiers connecteurs certifiés : Cisco IOS-XE, FortiGate, Proxmox VE | feature | enterprise | 10 |
| R4-09 | [`multimate-collector`](https://github.com/M-ultimate/multimate-collector) | Flux réseau NetFlow/IPFIX/sFlow | feature | standard | 5 |
| R4-10 | [`multimate-agent`](https://github.com/M-ultimate/multimate-agent) | Agent macOS | feature | standard | 8 |
| R4-11 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Gestion des licences et des capacités par édition | feature | enterprise | 4 |
| R4-12 | [`multimate-console`](https://github.com/M-ultimate/multimate-console) | Console v0.4 : PAM, playbooks, Zero Trust, HA | feature | standard | 10 |
| R4-13 | [`multimate-security-services`](https://github.com/M-ultimate/multimate-security-services) | Audit renforcé : export WORM et ancrage externe | security | enterprise | 4 |

## v0.5 — Gouvernance & Opérations Enterprise

**2027-09-01 → 2027-10-29** · Phase 4 Gouvernance + D Enterprise Operations

Prouver la conformité, gérer coûts, fournisseurs et données, et simuler l'infrastructure avant d'agir.

**Critères de sortie**

- Rapport de conformité CIS v8.1 avec preuve par contrôle
- Simulation de panne d'un lien principal avec services impactés avant exécution
- SIEM avancé : chaîne d'attaque simulée détectée et corrélée

| id | dépôt | tâche | type | édition | jp |
|---|---|---|---|---|---|
| R5-01 | [`multimate-enterprise`](https://github.com/M-ultimate/multimate-enterprise) | GRC : cadres, contrôles, preuves, exceptions | feature | enterprise | 10 |
| R5-02 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Conformité continue Standard (politiques internes) | feature | standard | 5 |
| R5-03 | [`multimate-enterprise`](https://github.com/M-ultimate/multimate-enterprise) | Gouvernance des données et vie privée | feature | enterprise | 6 |
| R5-04 | [`multimate-enterprise`](https://github.com/M-ultimate/multimate-enterprise) | Fournisseurs, contrats et SBOM | feature | enterprise | 6 |
| R5-05 | [`multimate-enterprise`](https://github.com/M-ultimate/multimate-enterprise) | Capacité, coûts et énergie (FinOps) | feature | enterprise | 6 |
| R5-06 | [`multimate-enterprise`](https://github.com/M-ultimate/multimate-enterprise) | Digital Twin v1 et graphe d'infrastructure | feature | enterprise | 12 |
| R5-07 | [`multimate-enterprise`](https://github.com/M-ultimate/multimate-enterprise) | Simulation : panne, changement, capacité | feature | enterprise | 10 |
| R5-08 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Simulation de base Standard (impact d'un changement) | feature | standard | 4 |
| R5-09 | [`multimate-security-services`](https://github.com/M-ultimate/multimate-security-services) | SIEM avancé et threat intelligence | security | enterprise | 10 |
| R5-10 | [`multimate-security-services`](https://github.com/M-ultimate/multimate-security-services) | HSM/KMS | security | enterprise | 6 |
| R5-11 | [`multimate-console`](https://github.com/M-ultimate/multimate-console) | Visualisation 3D avancée et rejeu de chronologie | feature | enterprise | 8 |
| R5-12 | [`multimate-enterprise-connectors`](https://github.com/M-ultimate/multimate-enterprise-connectors) | Connecteurs : VMware vSphere, Microsoft Entra ID, un EDR | feature | enterprise | 8 |

## v1.0 — GA

**2027-11-01 → 2027-12-17** · E Enterprise Intelligence (aperçu) + durcissement et mise en production

Publier M-Ultimate Eye of God 1.0 Standard et Enterprise, durcis, audités, documentés, avec un copilote borné en aperçu.

**Critères de sortie**

- Test d'intrusion externe sans vulnérabilité critique ou élevée ouverte
- Objectifs de charge atteints : 5 000 équipements, 5 000 événements/s
- Release 1.0 signée sur les canaux stable et LTS, migration Standard → Enterprise testée

| id | dépôt | tâche | type | édition | jp |
|---|---|---|---|---|---|
| R6-01 | [`multimate-enterprise`](https://github.com/M-ultimate/multimate-enterprise) | Copilote administratif en aperçu (outils bornés) | feature | enterprise | 10 |
| R6-02 | [`multimate-enterprise`](https://github.com/M-ultimate/multimate-enterprise) | Cause racine et analyse d'impact | feature | enterprise | 8 |
| R6-03 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Niveaux d'autonomie 0 à 4 configurables | feature | standard | 4 |
| R6-04 | [`multimate-core`](https://github.com/M-ultimate/multimate-core) | Durcissement et revue de sécurité interne | security | standard | 6 |
| R6-05 | [`multimate-release`](https://github.com/M-ultimate/multimate-release) | Test d'intrusion externe et correction | security | standard | 5 |
| R6-06 | [`multimate-deployment`](https://github.com/M-ultimate/multimate-deployment) | Tests de charge aux objectifs 1.0 | test | standard | 6 |
| R6-07 | [`multimate-enterprise`](https://github.com/M-ultimate/multimate-enterprise) | Migration Standard vers Enterprise | feature | enterprise | 4 |
| R6-08 | [`multimate-release`](https://github.com/M-ultimate/multimate-release) | Release 1.0 : canaux stable et LTS, mises à jour atomiques | infra | standard | 5 |
| R6-09 | [`multimate-docs`](https://github.com/M-ultimate/multimate-docs) | Documentation 1.0 Standard et Enterprise | docs | standard | 6 |
| R6-10 | [`multimate-console`](https://github.com/M-ultimate/multimate-console) | Console 1.0 : accessibilité, finitions, copilote | feature | standard | 6 |
| R6-11 | [`multimate-contracts`](https://github.com/M-ultimate/multimate-contracts) | Contrats 1.0 figés | infra | standard | 3 |
| R6-12 | [`multimate-docs`](https://github.com/M-ultimate/multimate-docs) | Juridique : licences validées, CLA, conditions Enterprise | docs | standard | 2 |
