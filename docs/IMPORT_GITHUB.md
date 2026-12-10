# Importer le projet complet dans GitHub

Créer un nouveau dépôt avec la visibilité souhaitée. Si son accès est privé, les autres membres devront être invités avant de pouvoir le consulter.

## Import manuel en deux lots

Le projet complet comporte plus de 100 fichiers. Des dossiers `lot_1` et `lot_2` sont fournis séparément pour faciliter le transfert par l’interface web.

1. Ouvrir la racine du dépôt GitHub, puis « Add file » → « Upload files ».
2. Ouvrir `lot_1` dans l’Explorateur, sélectionner **son contenu** et le glisser dans la page. Ne pas glisser le dossier `lot_1` lui-même.
3. Attendre la fin de l’envoi et cliquer sur « Commit changes ». Message conseillé : « Ajouter la collecte, les données et les traitements InterComm ».
4. Revenir à la racine du dépôt et recommencer avec **le contenu de `lot_2`**. Message conseillé : « Ajouter la plateforme, l’identité graphique et les validations ».
5. Vérifier à la racine la présence de `README.md`, `code/`, `data/`, `inputs/`, `site/`, `docs/`, `validation/` et `identite_graphique/`.

Les deux lots forment exactement le projet complet ; certains chemins de dossiers peuvent se retrouver dans les deux lots. GitHub doit y ajouter les fichiers, sans créer un niveau supplémentaire `lot_1/` ou `lot_2/`. Importer le contenu des lots, pas leurs ZIP.

## Après l’import

Le README explique le lancement local et les étapes du projet. `docs/HISTORIQUE_DU_PROJET.md` retrace le travail réalisé avant ce dépôt. Ces deux commits d’import ne doivent pas être présentés comme un historique de développement enregistré depuis le premier jour.

Ne pas mélanger cette livraison avec les anciens dossiers `InterComm_Plateforme`, `InterComm_GitHub` ou `fichiers_restants`. Cette livraison les remplace pour le nouveau dépôt. Aucun rapport PDF n’est à ajouter.
