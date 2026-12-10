# Architecture et circulation des données

1. **Collecte** : les scripts de `code/collecte_initiale/` téléchargent les sources, enregistrent leur provenance et extraient les tableaux. Les URL historiques peuvent évoluer ; ces scripts ne garantissent pas un nouveau téléchargement identique.
2. **Préparation et géographie** : `build_boundaries_final.py` reconstruit les contours, `match_final.py` rapproche les localités et les établissements. Les candidats ambigus restent exclus ou signalés.
3. **Calcul routier** : `build_routes_final.py` transforme les voies OSM admissibles en graphe orienté, applique les vitesses et les accès, puis calcule les temps vers les hôpitaux avec SciPy. Le raccordement au réseau ajoute une approche à pied. Le trafic et les restrictions de virage ne sont pas modélisés.
4. **Assemblage** : `assemble_final.py` produit les indicateurs et le JSON de l’application, avec des valeurs nulles pour les données absentes.
5. **Interface** : `data.js` fournit les données préparées, `model.js` contient les calculs interactifs, `app.js` pilote les filtres et les vues, `style.css` définit l’interface. Les sources HTML/CSS/JS se trouvent directement dans `site/dist/` : il n’existe pas de compilation frontend cachée.

Le serveur `serve.py` sert uniquement des fichiers sur l’interface locale 127.0.0.1. Les contrôles de modèle et de graphe sont distincts. Les comptes rendus de navigateur présents dans `validation/` concernent la version vérifiée avant mise en dépôt ; ils ne constituent pas une nouvelle exécution automatique sur chaque ordinateur.

Les scripts `code/branding/` conservent les générateurs de l’identité graphique. Ils utilisent Pillow et ReportLab, ainsi que des polices Windows installées localement. Les SVG/PNG livrés sont directement utilisables sur les autres systèmes ; aucune police n’est redistribuée. Les exports PNG peuvent être produits à partir des SVG avec un outil compatible.
