# Collecte, exploration et préparation des données

## Sources et emplacement

| Source | Originaux et extraits | Utilisation |
| --- | --- | --- |
| HCP, RGPH 2024, douars | `inputs/sources_officielles/hcp_douars.xlsx`, feuilles extraites dans `inputs/extraits/` | Population, ménages et distances moyennes aux services |
| HCP, indicateurs territoriaux | `hcp_indicateurs.xlsx`, `hcp_population_territoires.csv` | Références territoriales, codes et population légale |
| Catalogue sanitaire public | Classeurs sanitaires, `essp_2025_tta.csv`, `hopitaux_2025_tta.csv` | Inventaire et catégories ; les noms de fichiers portant 2020 ne suffisent pas à déterminer le millésime de leur contenu |
| Ressources scolaires anciennes | Originaux publics examinés et profils dans `inputs/` | Exploration seulement ; exclus de la simulation d’une offre actuelle |
| OpenStreetMap / Geofabrik | Relations administratives, lieux/services minimisés, intermédiaires et références du PBF | Géographie, candidats d’appariement et graphe routier |

Les URL précises, les volumes, les empreintes et les dates disponibles sont conservés dans `inputs/manifest_collecte.json`. Certaines entrées documentent des échecs de téléchargement ou plusieurs essais ; elles ne prouvent pas que chaque source est utilisée. `data/sources.json` contient la sélection de références exposée dans l’application. Les originaux sont conservés pour la traçabilité, pas comme une validation de leur actualité.

## Déroulement de l’extraction

1. Télécharger les fichiers et consigner la provenance, le format reçu et les empreintes.
2. Examiner les feuilles et les premières lignes avec OpenPyXL ; utiliser xlrd pour les anciens formats XLS. Les extensions ne suffisent pas à déterminer le format réel.
3. Extraire les tableaux utiles, harmoniser les noms de colonnes, distinguer les doublons et conserver les valeurs masquées.
4. Filtrer les inventaires sanitaires sur la région étudiée et documenter les variantes de noms et les catégories.
5. Extraire d’OSM les limites, lieux, services et voies. Le premier rectangle géographique d’exploration ne doit pas être confondu avec le contour administratif régional.
6. Produire les premiers candidats d’appariement puis contrôler les correspondances avant les calculs finaux.

Les scripts correspondants sont `audit_data.py`, `audit_more.py`, `audit_osm.py`, `audit_finalize.py` et `audit_matches.py` dans `code/collecte_initiale/`. Ils sont historiques et peuvent écrire dans leur espace de travail ou relancer des téléchargements. Lire la procédure de reproduction avant de les exécuter.

## Exemples et dictionnaire

`data/echantillons/` contient les cinq premières lignes des principaux CSV finaux, sans modifier les fichiers complets. Ces échantillons servent à lire les colonnes ; ils ne représentent pas statistiquement la région. `data/DICTIONNAIRE.txt` explique les champs livrés.

`data/douars_diagnostic.csv` relie l’identifiant du douar, les libellés, le code communal dérivé, la population, les ménages et les distances. `communes_diagnostic.csv` présente l’agrégation communale ; `hopitaux_reperes.csv` décrit les établissements conservés pour le modèle. Le jeu JSON expose également les valeurs absentes comme `null` et les matrices alignées sur l’ordre des localités et hôpitaux.

## Limites à conserver dans toute présentation

- Les « X » du HCP ne sont pas des zéros. Les moyennes utilisent uniquement les observations renseignées et la pondération par les ménages.
- Un nombre d’habitants appartenant à des douars dont la distance moyenne dépasse un seuil n’est pas un décompte individuel des personnes éloignées.
- Les inventaires sanitaires ne fournissent pas à eux seuls les coordonnées validées, capacités, personnels, horaires ou fréquentations.
- Les coordonnées de localités et d’établissements sont des appariements candidats contrôlés ; la couverture du modèle routier reste partielle.
- La règle de dérivation du code communal est empirique et nécessite une confirmation du producteur.
- Les ressources scolaires anciennes ne permettent pas une simulation fiable des bassins actuels.
- Les temps du modèle reposent sur des hypothèses de vitesse et un graphe OSM ; ils ne sont pas des mesures de trajets réels.

## Fichiers volumineux et minimisation

Le PBF national d’environ 245 Mo, l’ancien extrait routier de plus de 100 Mo et les caches du graphe ne sont pas inclus dans l’import GitHub. Le PBF de la collecte initiale reste disponible dans le projet d’origine et son empreinte est enregistrée. La consultation et le rejeu des scénarios fonctionnent sans ces fichiers ; un recalcul intégral du graphe exige le PBF historique.

L’extrait OSM des lieux/services inclus est minimisé : les tags de noms, de lieux et de services sont conservés, les contacts inutiles retirés. Les empreintes sources décrivent les originaux ; les empreintes de `validation/empreintes_depot.json` décrivent cette livraison. Les originaux publics étudiés peuvent contenir des colonnes annexes inutilisées ; ne pas les assimiler au jeu final de l’application.
