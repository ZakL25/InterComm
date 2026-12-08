"""Archive de transformation ponctuelle ; ne pas lancer sur la version actuelle."""
import os
if os.environ.get('INTERCOMM_EXECUTER_ARCHIVE_UI') != '1':
    raise SystemExit('Archive historique : dépend d’une ancienne interface. Lire docs/HISTORIQUE_DU_PROJET.md avant toute utilisation.')
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parents[1];DIST=ROOT/'outputs/InterComm_Final/site/dist'
def replace(s,old,new):
    assert old in s,old[:80]
    return s.replace(old,new)
html=(DIST/'index.html').read_text(encoding='utf8')
navicons=['<path d="M3 4l6-2 6 2 6-2v17l-6 2-6-2-6 2zM9 2v17M15 4v17"/>','<circle cx="5" cy="6" r="3"/><circle cx="19" cy="6" r="3"/><circle cx="12" cy="19" r="3"/><path d="M8 6h8M7 9l4 7M17 9l-4 7"/>','<path d="M5 3h10l4 4v14H5zM14 3v5h5M8 12h8M8 16h6"/>']
nav=''.join(f'<button id="tab-{key}" role="tab" aria-controls="{key}" aria-selected="{str(i==0).lower()}" data-tab="{key}" class="nav-item'+(' active' if i==0 else '')+f'"><svg class="nav-icon" viewBox="0 0 24 24" aria-hidden="true">{navicons[i]}</svg><span><strong>{title}</strong><small>{sub}</small></span></button>' for i,(key,title,sub) in enumerate([('diagnostic','Accès aux services','Observer les écarts'),('simulation','Coopération communale','Explorer les scénarios'),('qualite','Sources & méthode','Comprendre les résultats')]))
start=html.index('<body>');end=html.index('<section id="diagnostic"')
html=html[:start]+'''<body><a class="skip-link" href="#main">Aller au contenu</a><aside class="sidebar"><a class="brand" href="#diagnostic" aria-label="InterComm accueil"><span class="mark"><svg viewBox="0 0 28 34" fill="none" aria-hidden="true"><path d="M5 29V15a9 9 0 0118 0v14M11 29V17a3 3 0 016 0v12" stroke="white" stroke-width="2"/><path d="M2 29h24" stroke="white" stroke-width="2"/></svg></span>InterComm</a><p class="brand-sub">LES TERRITOIRES EN LIEN</p><p class="nav-label">EXPLORER LA RÉGION</p><nav role="tablist" aria-label="Vues du projet">'''+nav+'''</nav><div class="sidebar-bottom"><div class="region-note"><strong>Tanger-Tétouan-Al Hoceïma</strong>Des données pour éclairer<br>la décision locale.</div><p class="team-label">Équipe MZH<br>Datathon Data-Territoires 2026</p></div></aside><header class="topbar"><div class="breadcrumb"><strong>Observatoire territorial</strong><span id="viewName">Accès aux services</span></div><div class="top-actions"><span class="local-tag">Version locale</span><span class="avatar" aria-label="Équipe MZH">MZH</span></div></header><main id="main"><section class="intro"><div class="intro-copy"><p class="eyebrow">ÉDUCATION ET SANTÉ DANS LE NORD DU MAROC</p><h1>Comprendre l’accès aux services.<br><em>Penser au-delà de sa commune.</em></h1><p class="lead">Explorez les écarts entre territoires et les liens possibles entre communes pour mieux orienter l’action locale.</p><div class="hero-source"><span>146 communes</span><span>RGPH 2024</span><span>Santé 2025</span></div></div><div class="hero-art" aria-hidden="true"><svg viewBox="0 0 235 185" fill="none"><path d="M0 156l43-39 27 14 48-59 47 48 35-18 35 54" fill="#d7e5f5"/><path d="M30 170V69a31 31 0 0162 0v101" fill="#b4cfee"/><path d="M42 170V73a19 19 0 0138 0v97" fill="#eaf2fc"/><path d="M90 170V47a42 42 0 0184 0v123" fill="#6d9fd5"/><path d="M105 170V54a27 27 0 0154 0v116" fill="#eef5fd"/><path d="M114 170V61a18 18 0 0136 0v109" fill="#2267b5"/><path d="M148 170V94a28 28 0 0156 0v76" fill="#e2d5bf"/><path d="M160 170V99a16 16 0 0132 0v71" fill="#f8f4ed"/><path d="M7 170h217M20 177h197" stroke="#92b3d8" stroke-width="2"/><path d="M73 135h18M73 143h18M73 151h18" stroke="#2267b5" stroke-width="2"/><circle cx="201" cy="30" r="13" fill="#e7dccb"/></svg></div></section>'''+html[end:]
for key in ['diagnostic','simulation','qualite']:
    html=html.replace(f'id="{key}" class="view"',f'id="{key}" class="view" role="tabpanel" aria-labelledby="tab-{key}"')
html=html.replace('DISTANCES PUBLIÉES PAR LE HCP','DIAGNOSTIC À PARTIR DES DONNÉES HCP').replace('Où l’accès reste-t-il difficile ?','Où l’accès aux services est-il le plus difficile ?')
html=html.replace('id="export" class="outline"','id="export" class="primary"')
a=html.index('<div class="controls">');b=html.index('<div id="kpis"',a)
filters=html[a:b].strip()
filters=filters.replace('<span id="thresholdLabel">','<span id="thresholdLabel" class="rangevalue">')
html=html[:a]+'<div class="filterbox"><div class="filterheading"><span>Définir votre périmètre</span><button id="resetFilters" class="quiet">Réinitialiser les filtres</button></div>'+filters+'<p class="filter-help">Le seuil sert à explorer les écarts. Il ne représente pas une norme de distance d’accès.</p></div>'+html[b:]
insight='<div id="insight" class="insight" role="status"><svg class="insight-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M9 18h6M10 21h4M8 14a7 7 0 118 0c-1 1-1 2-1 3H9c0-1 0-2-1-3z"/></svg><div><strong>À retenir sur votre sélection</strong><p id="insightText"></p></div></div>'
html=replace(html,'<div class="workspace"><article class="panel mapPanel">',insight+'<div class="workspace"><article class="panel mapPanel">')
a=html.index('<div class="legend">');b=html.index('<p class="annotation">Sélectionnez',a)
html=html[:a]+'''<div class="map-area"><svg class="mapsvg" id="map" viewBox="0 0 800 540" role="group" aria-label="Carte interactive des communes, colorées selon les distances rurales publiées"></svg><div id="mapTooltip" class="map-tooltip" hidden></div></div><div class="map-legend"><div class="legend"><span>0 km</span><span class="gradient"></span><span id="legendMax"></span></div><div class="legend"><span class="swatch"></span>Hors périmètre ou non renseigné</div></div>'''+html[b:]
html=html.replace('<span>Tri par distance moyenne décroissante</span>','<span id="resultCount"></span>')
a=html.index('<label class="search">');b=html.index('<div class="tablewrap">',a)
html=html[:a]+'''<div class="table-toolbar"><label class="search">Rechercher une commune<input id="search" type="search" placeholder="Ex. Bni Boufrah" autocomplete="off"></label><label class="sort">Classer les communes<select id="sort"><option value="distance">Distance décroissante</option><option value="population">Habitants au-delà du seuil</option><option value="name">Nom de la commune</option></select></label></div>'''+html[b:]
html=html.replace('Communes à examiner en priorité','Explorer les communes de la sélection').replace('Quelles dépendances potentielles ?','Quelles communes pourraient coopérer ?')
html=html.replace('MODÈLE EXPLORATOIRE · SOUS-ENSEMBLE DOCUMENTÉ','SCÉNARIOS SUR UNE OFFRE HOSPITALIÈRE PARTIELLE')
# Critical caveat stays visible above all scenario results.
a=html.index('<div class="notice">');b=html.index('<div id="routeKpis"',a)
section=html[a:b];control=section.index('<div class="controls">')
section=section[:control]+'<div class="filterbox"><div class="filterheading"><span>Configurer le scénario</span><button id="resetScenario" class="quiet">Revenir à la référence</button></div>'+section[control:]+'</div>'
html=html[:a]+section+html[b:]
html=html.replace('<svg id="flowmap"','<svg class="mapsvg" id="flowmap"').replace('Points turquoise :','Points bleus :')
html=html.replace('Des résultats dont on peut lire les conditions.','Des résultats à lire avec leurs sources')
html=html.replace('<p><a href="resources/InterComm_Rapport_final.pdf"','<p class="documents"><a href="resources/InterComm_Rapport_final.pdf"')
html=html.replace('</a> · <a href="resources/InterComm_Guide_soutenance.pdf"','</a><a href="resources/InterComm_Guide_soutenance.pdf"')
html=html.replace('<link rel="stylesheet" href="style.css">','<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="style.css">')
(DIST/'index.html').write_text(html,encoding='utf8');shutil.copy2(ROOT/'work/style_v2.css',DIST/'style.css')
(DIST/'favicon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><rect width="40" height="40" rx="10" fill="#2267b5"/><path d="M10 32V19a10 10 0 0120 0v13M17 32V20a3 3 0 016 0v12" fill="none" stroke="white" stroke-width="2"/></svg>',encoding='utf8')
print('HTML_CSS_UPDATED')
