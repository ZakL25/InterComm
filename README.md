# InterComm — Équipe MZH

InterComm explore l’accès aux services d’éducation et de santé et la coopération communale dans la région Tanger-Tétouan-Al Hoceïma. Ce dépôt rassemble le code de la plateforme, les données préparées, les sources collectées, les traitements et la trace des étapes du travail pour le Datathon Data-Territoires 2026.

## Lancer la plateforme

Télécharger et extraire le dépôt, puis depuis sa racine :

```sh
python code/serve.py
```

Ouvrir **http://127.0.0.1:8765**. Sous Windows, utiliser `py` si nécessaire. Le serveur utilise uniquement la bibliothèque standard de Python ; aucune installation npm ou pip n’est nécessaire pour consulter la plateforme. Arrêter avec Ctrl+C. Si le port est occupé : `python -m http.server 8766 --bind 127.0.0.1 --directory site/dist`, puis ouvrir le port 8766.

Le fichier `DEMARREZ_ICI.html` permet aussi d’ouvrir directement l’interface dans un navigateur. L’application est statique : les interactions et les simulations s’exécutent dans le navigateur, sans compte ni base de données serveur.

## Retrouver chaque étape

| Emplacement | Rôle |
| --- | --- |
| `docs/HISTORIQUE_DU_PROJET.md` | Étapes réalisées, décisions et correspondance avec les fichiers |
| `docs/EXTRACTION_ET_DONNEES.md` | Sources, échantillons, extraction, couverture et exclusions |
| `inputs/sources_officielles/` | Fichiers publics originaux examinés, y compris des sources écartées |
| `inputs/manifest_collecte.json` | URL, dates disponibles, empreintes, volumes et échecs de collecte |
| `inputs/exploration/` | Profils des fichiers et bilans techniques de la collecte initiale |
| `inputs/extraits/` | Tableaux et extraits utiles aux traitements |
| `inputs/intermediaires/` | Géométries, appariements et matrice pour réassembler le produit final |
| `code/collecte_initiale/` | Collecte, extraction et premiers rapprochements |
| `code/` | Géométries, appariement, calcul routier, assemblage, serveur et contrôles |
| `data/` | Données finales lisibles séparément : JSON, CSV, GeoJSON et NPZ |
| `data/audit/` | Appariements, candidats exclus et éléments de qualité |
| `site/dist/` | Code de l’interface et données intégrées dans `data.js` |
| `code/historique_ui/` | Archives des transformations ponctuelles de l’interface, désactivées par défaut |
| `code/branding/` et `identite_graphique/` | Générateurs, logos, icônes et identité visuelle |
| `validation/` | Contrôles techniques et empreintes du contenu livré |

Commencer par [l’historique du projet](docs/HISTORIQUE_DU_PROJET.md), puis [l’extraction des données](docs/EXTRACTION_ET_DONNEES.md) et [la reproduction des traitements](docs/REPRODUCTION.md). L’historique est reconstitué à partir des scripts et artefacts conservés ; il ne représente pas un ancien historique de commits Git.

## Où sont les données de la plateforme ?

`data/intercomm.json` contient le jeu final sous une forme lisible et exportable. `site/dist/data.js` embarque le même objet pour que la plateforme fonctionne sans requête à un serveur de données. Les CSV servent à consulter les tableaux ; les GeoJSON conservent les contours ; `travel_matrix.npz` contient les matrices de temps. Cette duplication entre JSON et JavaScript est volontaire et contrôlée.

## Vérifier les résultats

Avec Node.js 20 ou ultérieur, sans dépendances npm :

```sh
node code/test_model.cjs
node code/replay.cjs
```

Le premier script exécute 12 contrôles du modèle ; le second rejoue les scénarios. Ils actualisent respectivement `validation/verification.json` et `data/scenarios.json`. Les contrôles de graphe nécessitent le recalcul complet décrit dans la procédure de reproduction. Pour contrôler les fichiers livrés avant modification : `python code/verify_repository.py`.

## Périmètre

Le diagnostic comprend 3 017 douars et 146 communes. Les valeurs masquées restent absentes et les distances moyennes sont pondérées par les ménages renseignés. La simulation porte sur 1 036 douars routables, soit 570 354 habitants, vers 8 hôpitaux repérés. Elle utilise des hypothèses de vitesse et ne représente ni les flux réels de patients, ni les capacités d’accueil, ni toute l’offre régionale. Le rattachement des codes de douars aux communes reste à confirmer administrativement. L’éducation dispose d’un diagnostic des distances, sans simulation de bassins scolaires actuels.

## Importer dans un nouveau dépôt GitHub

Importer **le contenu de ce dossier à la racine** du nouveau dépôt, en conservant les sous-dossiers. Ne pas importer seulement le ZIP ou l’ancien dossier `InterComm_Plateforme` de 23 fichiers. Pour l’import manuel en deux lots, suivre [IMPORT_GITHUB.md](docs/IMPORT_GITHUB.md).

Ce projet ne contient aucun PDF de rapport ou de soutenance, ni lien vers ces PDF dans la plateforme. Le PBF national volumineux et les caches de graphe sont conservés hors Git ; les sources, empreintes et instructions nécessaires au recalcul sont documentées. Aucun hébergement n’est activé par l’import.

## Attribution

Sources principales : HCP/RGPH 2024, inventaires sanitaires étudiés pour 2025 et OpenStreetMap (instantané collecté le 22 novembre 2026). Les fichiers publics explorés ne sont pas tous utilisés dans le modèle. Voir [sources et droits](docs/SOURCES_ET_DROITS.md). © Les contributeurs OpenStreetMap, données sous ODbL ; les autres sources conservent les conditions de leur producteur.

Équipe MZH : profils Data & AI, développement et cybersécurité.
