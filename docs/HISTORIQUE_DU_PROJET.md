# Étapes du projet InterComm

Cette chronologie décrit le travail conservé dans les fichiers du projet. Elle ne constitue pas un historique de commits antérieurs et n’attribue pas de dates fictives aux étapes. Le manifeste situe la collecte principale au 22 novembre 2026 ; les métadonnées de préparation finale indiquent le 8 décembre 2026.

## 1. Définir la question territoriale

L’objectif retenu est d’examiner les inégalités d’accès aux services et les dépendances entre communes de Tanger-Tétouan-Al Hoceïma. Le périmètre privilégie l’éducation et la santé, avec une plateforme d’aide à l’exploration et à la discussion territoriale.

## 2. Collecter et inventorier les sources publiques

`audit_data.py` explore les sources HCP et le catalogue de données sanitaires, télécharge les fichiers et établit un manifeste et des profils. `audit_more.py` complète la recherche, extrait les tableaux HCP et sanitaires et examine les ressources scolaires. Les originaux publics et les bilans sont conservés dans `inputs/`.

## 3. Explorer, corriger les formats et évaluer les limites

`audit_finalize.py` normalise les colonnes et traite les fichiers anciens, dont une ressource scolaire portant une extension CSV mais contenant un ancien classeur XLS. L’inventaire scolaire ancien n’est pas utilisé pour simuler l’offre actuelle. Les valeurs HCP « X » restent des données absentes. Les bilans d’exploration sont des documents historiques : les choix du modèle final décrits plus loin priment sur les pistes qu’ils proposent.

## 4. Ajouter la géographie et examiner les rapprochements

`audit_osm.py` extrait les lieux, services, voies et relations administratives du PBF national OSM. `audit_matches.py` propose les premiers rapprochements entre noms sanitaires et références HCP. `build_boundaries_final.py` reconstruit ensuite les contours communaux. Le code HCP dérivé des identifiants de douars repose sur une règle empirique documentée ; il ne constitue pas une correspondance officielle validée.

## 5. Apparier les localités et les établissements

`match_final.py` combine normalisation des noms, contexte communal et inclusion spatiale. Les candidats ambigus et doublons sont exclus ou consignés. Les données finales distinguent 1 316 douars appariés et 1 036 douars routables. Le modèle hospitalier conserve un sous-ensemble de 8 établissements repérés ; ce sous-ensemble ne représente pas toute l’offre de soins.

## 6. Construire le modèle routier

`build_routes_final.py` crée un graphe orienté, tient compte des sens uniques et des interdictions explicites, applique les vitesses retenues et calcule les plus courts temps vers les hôpitaux. Le raccordement aux voies ajoute une approche à pied. Le trafic, les capacités, les restrictions de virage et les obstacles saisonniers ne sont pas modélisés. Les caches volumineux restent hors du dépôt.

## 7. Assembler les indicateurs et les scénarios

`assemble_final.py` produit le jeu final, les statistiques et les exports, sans remplacer les données absentes par zéro. `model.js` porte la logique interactive partagée avec les contrôles ; `replay.cjs` rejoue la référence et les scénarios de retrait hospitalier ou de vitesse réduite. Les flux simulés expriment l’affectation aux hôpitaux repérés ; ce ne sont pas des déplacements observés.

## 8. Construire et améliorer l’interface

Les fichiers courants sont dans `site/dist/`. L’interface comporte « Accès aux services », « Coopération communale » et « Sources & méthode », avec filtres, carte, recherche, tableaux et exports. La refonte a adopté les bleus, le beige et le blanc inspirés du nord marocain. Les scripts ponctuels conservés dans `code/historique_ui/` dépendent d’anciennes versions de l’interface : ils sont désactivés par défaut et ne doivent pas être relancés sur l’état actuel.

## 9. Développer l’identité graphique

`code/branding/` conserve les générateurs des arches reliées, des variantes du logo et du mot-symbole modernisé. Les SVG, PNG, icônes et jetons sont conservés dans `identite_graphique/`. Le mot-symbole est converti en tracés ; aucun fichier de police n’est distribué. Certains générateurs utilisent des polices Windows et des outils d’export locaux ; les ressources finales sont utilisables directement ailleurs.

## 10. Contrôler et préparer le partage

Les vérifications du modèle portent sur les populations, les valeurs absentes, la cohérence des temps, la conservation des affectations et le comportement des scénarios. Les contrôles de graphe et de navigateur archivés sont conservés dans `validation/`, avec leur périmètre et leurs dates propres. Ils ne prétendent pas être exécutés à nouveau à chaque import GitHub. La présente livraison retire les PDF et leurs liens de la plateforme ; les sources et calculs sont conservés pour permettre l’examen du travail.

## Travaux non réalisés

La simulation de bassins scolaires actuels, les capacités réelles des équipements, les flux observés, la validation terrain des appariements et l’intégration de toute l’offre publique ne font pas partie de cette version. Le dépôt permet de reprendre ces pistes sans les présenter comme achevées.
