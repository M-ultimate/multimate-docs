#!/usr/bin/env python3
"""Synchronises roadmap/roadmap-2027.yaml with GitHub and regenerates roadmap/ROADMAP.md.

    python3 tools/roadmap_sync.py --markdown          # only regenerate ROADMAP.md
    python3 tools/roadmap_sync.py --github            # create/update milestones, labels, issues (uses `gh`)

Idempotent: an issue is identified by its "[R1-01]" prefix, a milestone by its title, a label by its
name. Existing items are updated, never duplicated. Needs `gh` authenticated with write access to the
repositories of the M-ultimate organisation.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import yaml

ORG = "M-ultimate"
ROOT = Path(__file__).resolve().parents[1]
DATA = yaml.safe_load((ROOT / "roadmap/roadmap-2027.yaml").read_text(encoding="utf-8"))

LABELS = {
    "type:feature": ("1f6feb", "Nouvelle fonctionnalité"),
    "type:security": ("d73a4a", "Sécurité"),
    "type:test": ("0e8a16", "Tests et validation"),
    "type:infra": ("5319e7", "Build, CI, release, déploiement"),
    "type:docs": ("c5def5", "Documentation"),
    "edition:standard": ("00ff9c", "Édition Standard (open source)"),
    "edition:enterprise": ("ff3b5c", "Édition Enterprise"),
    "roadmap-2027": ("0a0e14", "Planifié dans la roadmap 2027"),
}


def milestone_title(r: dict) -> str:
    return f"{r['id']} — {r['name']}"


def gh(*args: str, data: dict | None = None) -> object:
    cmd = ["gh", "api", *args]
    if data is not None:
        cmd += ["--input", "-"]
    res = subprocess.run(cmd, input=json.dumps(data) if data is not None else None,
                         capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"gh api {' '.join(args)}: {res.stderr.strip() or res.stdout.strip()}")
    return json.loads(res.stdout) if res.stdout.strip() else None


def issue_body(r: dict, t: dict) -> str:
    edition = t.get("edition", "standard")
    lines = [
        f"**Release :** {milestone_title(r)} · échéance {r['due']}  ",
        f"**Phase :** {r['phase']}  ",
        f"**Édition :** {edition} · **Estimation :** {t['est']} jours-personne  ",
        "",
        "### Objectif de la release",
        r["goal"],
        "",
        "### Critères d'acceptation",
        *[f"- [ ] {a}" for a in t["accept"]],
        "",
        "### Définition de terminé",
        "- [ ] Code revu et mergé, CI verte",
        "- [ ] Tests des chemins de refus pour tout ce qui touche la sécurité",
        "- [ ] Contrats mis à jour d'abord dans multimate-contracts si une interface change",
        "- [ ] Documentation et statut mis à jour dans multimate-docs",
        "",
        f"<sub>Généré depuis [roadmap-2027.yaml](https://github.com/{ORG}/multimate-docs/blob/main/roadmap/roadmap-2027.yaml) "
        f"· id `{t['id']}` · modifier le plan là-bas, pas ici.</sub>",
    ]
    return "\n".join(lines)


def sync_github() -> None:
    by_repo: dict[str, list[tuple[dict, dict]]] = defaultdict(list)
    for r in DATA["releases"]:
        for t in r["tasks"]:
            by_repo[t["repo"]].append((r, t))

    for repo, items in sorted(by_repo.items()):
        base = f"repos/{ORG}/{repo}"
        existing_labels = {l["name"] for l in gh(f"{base}/labels?per_page=100")}
        for name, (color, desc) in LABELS.items():
            payload = {"name": name, "color": color, "description": desc}
            if name in existing_labels:
                gh("-X", "PATCH", f"{base}/labels/{name.replace(':', '%3A')}", data={"new_name": name, "color": color, "description": desc})
            else:
                gh("-X", "POST", f"{base}/labels", data=payload)

        milestones = {m["title"]: m["number"] for m in gh(f"{base}/milestones?state=all&per_page=100")}
        for r in {id(r): r for r, _ in items}.values():
            title = milestone_title(r)
            payload = {"title": title, "description": f"{r['goal']}\n\nSortie : " + " ; ".join(r["exit"]),
                       "due_on": f"{r['due']}T23:59:00Z"}
            if title in milestones:
                gh("-X", "PATCH", f"{base}/milestones/{milestones[title]}", data=payload)
            else:
                milestones[title] = gh("-X", "POST", f"{base}/milestones", data=payload)["number"]

        issues = {}
        page = 1
        while True:
            batch = gh(f"{base}/issues?state=all&per_page=100&page={page}")
            issues.update({i["title"].split("]")[0] + "]": i["number"] for i in batch
                           if "pull_request" not in i and i["title"].startswith("[R")})
            if len(batch) < 100:
                break
            page += 1
        created = updated = 0
        for r, t in items:
            payload = {
                "title": f"[{t['id']}] {t['title']}",
                "body": issue_body(r, t),
                "milestone": milestones[milestone_title(r)],
                "labels": [f"type:{t['type']}", f"edition:{t.get('edition', 'standard')}", "roadmap-2027"],
            }
            key = f"[{t['id']}]"
            if key in issues:
                gh("-X", "PATCH", f"{base}/issues/{issues[key]}", data=payload)
                updated += 1
            else:
                gh("-X", "POST", f"{base}/issues", data=payload)
                created += 1
        print(f"{repo}: {created} created, {updated} updated, {len(items)} tasks")


def markdown() -> str:
    p = DATA["project"]
    total = sum(t["est"] for r in DATA["releases"] for t in r["tasks"])
    n = sum(len(r["tasks"]) for r in DATA["releases"])
    o = [f"# {p['name']}", "",
         f"Du {p['start']} au {p['end']} · {len(DATA['releases'])} releases · {n} tâches · {total} jours-personne · "
         f"hypothèse : {p['team_assumption']}.", "",
         f"Chaque tâche est une issue dans son dépôt, rattachée au milestone de sa release et au projet "
         f"[M-Ultimate Eye of God — Roadmap 2027](https://github.com/orgs/{ORG}/projects). "
         "Source unique : [`roadmap-2027.yaml`](roadmap-2027.yaml).", "",
         "| Release | Période | Phase | Tâches | jp |", "|---|---|---|---|---|"]
    for r in DATA["releases"]:
        o.append(f"| **{milestone_title(r)}** | {r['start']} → {r['due']} | {r['phase']} | {len(r['tasks'])} | "
                 f"{sum(t['est'] for t in r['tasks'])} |")
    for r in DATA["releases"]:
        o += ["", f"## {milestone_title(r)}", "", f"**{r['start']} → {r['due']}** · {r['phase']}", "", r["goal"], "",
              "**Critères de sortie**", ""] + [f"- {e}" for e in r["exit"]] + ["",
              "| id | dépôt | tâche | type | édition | jp |", "|---|---|---|---|---|---|"]
        for t in r["tasks"]:
            o.append(f"| {t['id']} | [`{t['repo']}`](https://github.com/{ORG}/{t['repo']}) | {t['title']} | "
                     f"{t['type']} | {t.get('edition', 'standard')} | {t['est']} |")
    return "\n".join(o) + "\n"


def project_script() -> str:
    repos = sorted({t["repo"] for r in DATA["releases"] for t in r["tasks"]})
    dates = "\n".join(f'  ["{milestone_title(r)}"]="{r["start"]} {r["due"]}"' for r in DATA["releases"])
    return f"""#!/usr/bin/env bash
# Creates the GitHub Project "{DATA['project']['name']}" in the {ORG} organisation, links the
# {len(repos)} repositories, adds every roadmap issue and fills the fields Estimation, Début and Échéance
# (used by the Roadmap view). Generated by tools/roadmap_sync.py — run on your machine:
#   gh auth refresh -s project      # once: gives gh the "project" scope
#   ./roadmap/create-github-project.sh
set -euo pipefail
ORG={ORG}
TITLE="{DATA['project']['name']}"
REPOS=({' '.join(repos)})
declare -A DATES=(
{dates}
)

NUM=$(gh project list --owner "$ORG" --format json --jq ".projects[] | select(.title==\\"$TITLE\\") | .number" || true)
if [ -z "$NUM" ]; then
  NUM=$(gh project create --owner "$ORG" --title "$TITLE" --format json --jq .number)
  echo "created project #$NUM"
fi
PID=$(gh project view "$NUM" --owner "$ORG" --format json --jq .id)
gh project edit "$NUM" --owner "$ORG" --visibility PUBLIC \
  --description "Plan 2027 de M-Ultimate Eye of God : 6 releases, {sum(len(r['tasks']) for r in DATA['releases'])} tâches. Source : multimate-docs/roadmap/roadmap-2027.yaml" >/dev/null

field_id() {{ gh project field-list "$NUM" --owner "$ORG" --format json --jq ".fields[] | select(.name==\\"$1\\") | .id"; }}
for f in "Estimation:NUMBER" "Début:DATE" "Échéance:DATE"; do
  name=${{f%%:*}}; type=${{f##*:}}
  [ -n "$(field_id "$name")" ] || gh project field-create "$NUM" --owner "$ORG" --name "$name" --data-type "$type" >/dev/null
done
F_EST=$(field_id "Estimation"); F_START=$(field_id "Début"); F_DUE=$(field_id "Échéance")

for repo in "${{REPOS[@]}}"; do
  gh project link "$NUM" --owner "$ORG" --repo "$ORG/$repo" >/dev/null 2>&1 || true
  gh issue list -R "$ORG/$repo" --label roadmap-2027 --state all -L 200 --json url,milestone,body \
    --jq '.[] | [.url, .milestone.title, (.body | capture("Estimation :\\\\*\\\\* (?<n>[0-9]+)").n)] | @tsv' |
  while IFS=$'\t' read -r url ms est; do
    item=$(gh project item-add "$NUM" --owner "$ORG" --url "$url" --format json --jq .id)
    read -r start due <<< "${{DATES[$ms]}}"
    gh project item-edit --project-id "$PID" --id "$item" --field-id "$F_EST" --number "$est" >/dev/null
    gh project item-edit --project-id "$PID" --id "$item" --field-id "$F_START" --date "$start" >/dev/null
    gh project item-edit --project-id "$PID" --id "$item" --field-id "$F_DUE" --date "$due" >/dev/null
    echo "  + $url"
  done
done
echo "done: https://github.com/orgs/$ORG/projects/$NUM"
echo "In the project: add a Roadmap view (dates Début → Échéance) and a Board view grouped by Milestone."
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--github", action="store_true")
    ap.add_argument("--markdown", action="store_true")
    ap.add_argument("--project-script", action="store_true")
    a = ap.parse_args()
    if a.markdown or not (a.github or a.project_script):
        (ROOT / "roadmap/ROADMAP.md").write_text(markdown(), encoding="utf-8")
        print("wrote roadmap/ROADMAP.md")
    if a.project_script:
        out = ROOT / "roadmap/create-github-project.sh"
        out.write_text(project_script(), encoding="utf-8")
        out.chmod(0o755)
        print("wrote roadmap/create-github-project.sh")
    if a.github:
        sync_github()
    return 0


if __name__ == "__main__":
    sys.exit(main())
