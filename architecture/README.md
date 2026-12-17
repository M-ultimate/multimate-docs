# Diagrammes d'architecture

Fichiers `.drawio.svg` : GitHub les affiche comme images, et [diagrams.net](https://app.diagrams.net)
les ouvre pour modification (Fichier → Ouvrir). Ils sont générés par `python3 tools/diagrams.py` :
modifiez le générateur plutôt que les fichiers, sauf retouche ponctuelle.

| Fichier | Contenu |
|---|---|
| [01-composants](01-composants.drawio.svg) | Composants v0.1, langages, ports et flux |
| [02-modele-donnees](02-modele-donnees.drawio.svg) | Tables PostgreSQL et relations |
| [03-sequence-enrolement](03-sequence-enrolement.drawio.svg) | Enrôlement d'un agent, cas d'erreur |
| [04-cycle-vie-plugin](04-cycle-vie-plugin.drawio.svg) | États d'un plugin, refus et mise à jour |

![Composants](01-composants.drawio.svg)
