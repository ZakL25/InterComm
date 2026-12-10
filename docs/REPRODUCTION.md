# Reproduire les résultats

## Consultation et scénarios

Le serveur et les tests JavaScript décrits dans le README utilisent les données incluses. Le navigateur ne télécharge pas le PBF et ne reconstruit pas le graphe.

## Réassembler les données depuis les intermédiaires

Créer un environnement Python 3.12 ou ultérieur et installer les dépendances analytiques :

```sh
python -m venv .venv
python -m pip install -r code/requirements.txt
python code/prepare_workspace.py
```

Activer `.venv` avant l’installation (`.venv\Scripts\Activate.ps1` sous PowerShell ou `source .venv/bin/activate` sous Linux/macOS). La préparation construit `build/reproduction/`, copie les extraits et les intermédiaires puis lance uniquement l’assemblage. Elle ne modifie pas les données de l’application principale. La plateforme reconstruite se trouve dans `build/reproduction/outputs/InterComm_Final/site/dist/`.

Cette étape vérifie la transformation des intermédiaires vers le produit final. Elle ne recalcule pas les appariements ni les temps routiers.

## Recalcul complet depuis le PBF historique

Le PBF national d’environ 245 Mo est exclu du dépôt. Pour reproduire l’instantané, utiliser celui de la collecte initiale (empreinte enregistrée dans le manifeste), et non un fichier « latest » téléchargé à une autre date.

```sh
python code/prepare_workspace.py --pbf /chemin/vers/morocco-latest.osm.pbf --full
```

Le script copie le PBF dans l’espace de travail puis appelle `rebuild.py`, qui contrôle son empreinte avant tout recalcul. Les contours, appariements, graphe et assemblage sont alors relancés. Prévoir plusieurs minutes et de la mémoire disponible. Les extraits géographiques inclus sont ceux de la collecte ; les URL changeantes ne suffisent pas à garantir la reproduction du même instantané.

Après recalcul complet, définir `INTERCOMM_PROJECT_ROOT` vers le chemin absolu de `build/reproduction`, puis lancer `python code/test_graph_final.py` pour les quatre contrôles de graphe. Les graphes et caches restent locaux et sont ignorés par Git.

## Refaire la collecte

Les scripts `code/collecte_initiale/` conservent la logique de collecte et d’extraction. Leur racine de travail est configurable par `INTERCOMM_PROJECT_ROOT`. Les exécuter dans un espace séparé : ils peuvent écrire dans `outputs/audit_donnees_intercomm/` et modifier le manifeste. Ce sont des scripts historiques à examiner avant relance, pas un service de synchronisation automatique.

## Contrôler les empreintes

`python code/verify_repository.py` vérifie l’instantané livré à partir de `validation/empreintes_depot.json`. Les fichiers créés ultérieurement ne sont pas couverts. Les tests et le rejeu peuvent actualiser leurs fichiers de résultats ; un écart après une modification volontaire est attendu.

## Ordre des scripts de collecte historique

Dans un espace distinct, définir `INTERCOMM_PROJECT_ROOT` vers sa racine absolue, puis examiner et exécuter dans cet ordre : `audit_data.py`, `audit_more.py`, `audit_osm.py`, `audit_finalize.py`, `audit_matches.py`. La collecte fait des appels réseau et le PBF « latest » évolue ; cette relance ne garantit pas le même instantané que la collecte conservée. Les originaux de la livraison sont disponibles dans `inputs/sources_officielles/`. Les dépendances sont recensées dans `code/requirements.txt` ; certaines ne sont nécessaires qu’aux étapes analytiques ou graphiques.

Le téléchargement ou la lecture d’une source n’implique pas qu’elle ait été retenue dans le modèle. Les scripts historiques de l’interface sont archivés pour expliquer la refonte, pas pour reconstruire automatiquement tous ses états intermédiaires.
