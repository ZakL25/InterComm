from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
ROOT=Path(__file__).resolve().parents[2];B=ROOT/'identite_graphique'
BLUE='#2267B5';DEEP='#164D8C';INK='#173251';SAND='#EEE6D8';PALE='#EAF2FC';WHITE='#FFFFFF';MUTED='#5D6F83'
def font(size,bold=False):return ImageFont.truetype('C:/Windows/Fonts/seguisb.ttf' if bold else 'C:/Windows/Fonts/segoeui.ttf',size)
def text(d,xy,s,size=24,color=INK,bold=False):d.text(xy,s,font=font(size,bold),fill=color)
def logo(im,name,xy,width):
    a=Image.open(B/'png'/f'{name}.png').convert('RGBA');a.thumbnail((width,10000),Image.Resampling.LANCZOS);im.paste(a,xy,a)
board=Image.new('RGB',(1800,1550),'#FAFCFF');d=ImageDraw.Draw(board)
d.rectangle((1190,0,1800,470),fill=BLUE)
for j in range(3):
 for i in range(4):
  x=1190+i*150;y=-10+j*160;d.arc((x,y,x+125,y+125),180,360,fill='#4B83C2',width=2);d.line((x,y+63,x,y+160),fill='#4B83C2',width=2)
text(d,(80,57),'INTERCOMM / IDENTITÉ VISUELLE',18,DEEP,True);logo(board,'intercomm-logo',(72,165),1000);text(d,(90,373),'Les territoires en lien',33,DEEP)
logo(board,'intercomm-symbole-blanc',(1310,80),350);text(d,(1290,407),'ACCÈS  /  COOPÉRATION',18,WHITE,True)
d.line((80,495,1720,495),fill='#D7E2EF',width=2)
text(d,(80,535),'Un signe pour relier les territoires',34,INK,True);text(d,(80,595),'Deux arches, un même chemin.',27,DEEP)
text(d,(80,642),'L’architecture du nord rencontre les liens',23,MUTED);text(d,(80,678),'entre les communes et l’accès aux services.',23,MUTED)
for x,size in [(90,115),(265,82),(405,54)]:logo(board,'intercomm-symbole',(x,765),size)
text(d,(80,915),'UN SYMBOLE LISIBLE À PETITE TAILLE',16,MUTED,True)
text(d,(720,535),'Les couleurs du nord',34,INK,True)
palette=[('Bleu Chaouen',BLUE),('Bleu profond',DEEP),('Sable',SAND),('Brume',PALE),('Blanc',WHITE),('Encre',INK)]
for i,(name,col) in enumerate(palette):
 x=720+(i%3)*335;y=605+(i//3)*180;d.rounded_rectangle((x,y,x+300,y+98),radius=10,fill=col,outline='#D7E2EF' if col in [WHITE,PALE,SAND] else col,width=1);text(d,(x,y+110),name,21,INK,True);text(d,(x,y+142),col,17,MUTED)
d.rounded_rectangle((80,1015,870,1450),radius=18,fill=INK);text(d,(115,1045),'VERSION SUR FOND FONCÉ',16,'#C1D4EC',True);logo(board,'intercomm-logo-blanc',(120,1145),690);text(d,(120,1345),'Une signature pour la décision locale.',23,WHITE)
d.rounded_rectangle((910,1015,1720,1450),radius=18,fill=PALE);text(d,(950,1045),'TYPOGRAPHIE & INTERFACE',16,DEEP,True);text(d,(950,1105),'Segoe UI',56,INK,True);text(d,(950,1182),'Des données pour éclairer l’action locale.',24,DEEP);text(d,(950,1230),'Lisible, avec les polices du système.',23,MUTED)
d.rounded_rectangle((950,1300,1270,1370),radius=9,fill=BLUE);text(d,(980,1316),'Explorer la région',24,WHITE,True);d.rounded_rectangle((1300,1300,1680,1370),radius=9,fill=SAND);text(d,(1325,1316),'Les territoires en lien',24,INK)
text(d,(80,1490),'Équipe MZH',17,MUTED);text(d,(1280,1490),'Kit graphique / Décembre 2026',17,MUTED);board.save(B/'InterComm_Planche_identite.png')
# PDF mini-guide: visual board, then rules with native editable text.
pdfmetrics.registerFont(TTFont('Brand','C:/Windows/Fonts/segoeui.ttf'));pdfmetrics.registerFont(TTFont('BrandBold','C:/Windows/Fonts/seguisb.ttf'))
c=canvas.Canvas(str(B/'documentation/InterComm_Charte_graphique.pdf'),pagesize=(900,775));c.setTitle('InterComm - Identité graphique');c.setAuthor('Équipe MZH');c.drawImage(ImageReader(board),0,0,width=900,height=775);c.showPage()
def txt(x,y,t,size=14,color=INK,bold=False):c.setFont('BrandBold' if bold else 'Brand',size);c.setFillColor(HexColor(color));c.drawString(x,y,t)
def para(x,y,s,width=770,size=12.5):
 line=''
 for word in s.split():
  nxt=(line+' '+word).strip()
  if pdfmetrics.stringWidth(nxt,'Brand',size)>width:txt(x,y,line,size,MUTED);line=word;y-=19
  else:line=nxt
 if line:txt(x,y,line,size,MUTED);y-=19
 return y
txt(55,721,'INTERCOMM / MINI-CHARTE',11,DEEP,True);txt(55,669,'Une identité cohérente sur chaque support',29,INK,True)
sections=[('Nom et signature','Le nom s’écrit InterComm, avec un I et un C majuscules. La signature est « Les territoires en lien ». Les arches évoquent les passages du nord marocain. Leur liaison exprime la coopération territoriale.'),('Logo et espace de protection','Préserver les proportions et les couleurs des fichiers. Laisser autour du logo un espace au moins égal au quart de la largeur du symbole. Largeur minimale conseillée : 160 px pour le logo horizontal et 24 px pour le symbole.'),('Fond clair, fond foncé et impression','Utiliser le logo principal sur fond blanc ou clair, la version blanche sur fond bleu ou foncé et la version monochrome pour les usages simples. Éviter les ombres, les déformations, les contours ajoutés et les fonds chargés.'),('Palette et lisibilité','Le bleu porte les actions et les données. Le bleu profond et l’encre servent aux titres et textes. Le sable accompagne les synthèses. Le blanc et la brume organisent les surfaces. Garder des textes foncés sur les fonds clairs.'),('Typographie et composants','Segoe UI pour l’interface, avec repli Arial puis sans-serif. Hiérarchie conseillée : titre 32 px, section 24 px, corps 16 px, libellé 14 px et métadonnées 12 px. Le mot-symbole est dessiné en tracés et ne dépend pas d’une police.'),('Utilisation des fichiers','Choisir le SVG dans l’application, le PNG transparent pour les documents courants. Le kit contient aussi un motif, huit pictogrammes et des jetons CSS et JSON. Aucun fichier de police ni aucune ressource externe n’est nécessaire.')]
y=612
for title,body in sections:txt(55,y,title,16,DEEP,True);y=para(55,y-26,body);y-=18
txt(55,24,'Équipe MZH / Décembre 2026',10,MUTED);c.save()
# Self-contained, printable HTML brand guide.
swatches=''.join(f'<article><div style="background:{v}"></div><b>{n}</b><code>{v}</code></article>' for n,v in palette)
rules=''.join(f'<h3>{title}</h3><p>{body}</p>' for title,body in sections)
html='''<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Identité graphique InterComm</title><style>body{font:16px/1.65 'Segoe UI',Arial,sans-serif;color:#173251;background:#f7f9fc;margin:0}main{max-width:1150px;margin:auto;padding:45px 25px}h1{font-size:42px;line-height:1.2}h2{font-size:28px}h3{font-size:20px;color:#164d8c}section{background:white;border:1px solid #dde5ee;border-radius:16px;margin:25px 0;padding:30px}.label{font-size:12px;letter-spacing:.12em;color:#164d8c}.hero{width:100%;max-width:770px;margin:30px 0}.board{width:100%;border-radius:12px}.palette{display:grid;grid-template-columns:repeat(3,1fr);gap:24px}.palette article>div{height:110px;border:1px solid #dde5ee;border-radius:9px}.palette b,.palette code{display:block;margin-top:8px}.versions{display:grid;grid-template-columns:1fr 1fr;gap:18px}.version{padding:26px;background:#eaf2fc;border-radius:10px}.version.dark{background:#173251;color:white}.version img{width:100%;margin:20px 0}a{color:#164d8c}.dark a{color:white}.downloads{display:flex;gap:15px;flex-wrap:wrap}.downloads a{background:#2267b5;color:white;text-decoration:none;border-radius:8px;padding:12px 18px}code{font-size:14px;color:#5d6f83}.muted{color:#5d6f83}@media(max-width:650px){main{padding:20px 15px}section{padding:20px}h1{font-size:32px}.palette{grid-template-columns:1fr 1fr}.versions{grid-template-columns:1fr}}</style><main><p class="label">INTERCOMM / ÉQUIPE MZH</p><h1>Les territoires en lien</h1><p class="muted">Une identité pour comprendre l’accès aux services et explorer les coopérations entre communes.</p><section><img class="hero" src="svg/intercomm-logo.svg" alt="InterComm, deux arches reliées et nom dessiné"><h2>Deux arches, un même chemin</h2><p>Une référence à l’architecture du nord du Maroc et aux liens entre territoires. Le logo est dessiné en tracés pour garder la même apparence sur tous les ordinateurs.</p><div class="downloads"><a href="documentation/InterComm_Charte_graphique.pdf">Lire la mini-charte PDF</a><a href="svg/intercomm-logo.svg" download>Logo principal SVG</a></div></section><section><h2>Une palette inspirée du nord marocain</h2><div class="palette">PALETTE</div></section><section><h2>Les déclinaisons</h2><div class="versions"><div class="version"><b>Principal / fond clair</b><img src="svg/intercomm-logo.svg" alt="Logo principal"><a href="png/intercomm-logo.png" download>PNG transparent</a></div><div class="version dark"><b>Blanc / fond foncé</b><img src="svg/intercomm-logo-blanc.svg" alt="Logo blanc"><a href="svg/intercomm-logo-blanc.svg" download>SVG blanc</a></div><div class="version"><b>Monochrome</b><img src="svg/intercomm-logo-monochrome.svg" alt="Logo monochrome"><a href="svg/intercomm-logo-monochrome.svg" download>SVG monochrome</a></div><div class="version"><b>Symbole et icône</b><img style="width:90px" src="svg/intercomm-symbole.svg" alt="Symbole"><img style="width:90px;margin-left:30px" src="svg/intercomm-icone-app.svg" alt="Icône d’application"><p><a href="svg/intercomm-symbole.svg" download>Symbole SVG</a> / <a href="svg/intercomm-icone-app.svg" download>Icône SVG</a></p></div></div></section><section><h2>Les règles d’utilisation</h2>RULES<p><a href="integration/tokens.css" download>Jetons CSS</a> / <a href="integration/identite.json" download>Palette et règles en JSON</a> / <a href="svg/intercomm-motif.svg" download>Motif SVG</a></p></section><section><h2>La planche d’identité</h2><img class="board" src="InterComm_Planche_identite.png" alt="Planche de présentation du logo, des couleurs, de la typographie et des déclinaisons"></section><p class="muted">Création vectorielle locale pour InterComm. Aucun fichier de police n’est redistribué. Les SVG sont réutilisables dans un éditeur vectoriel.</p></main></html>'''.replace('PALETTE',swatches).replace('RULES',rules)
(B/'Identite_InterComm.html').write_text(html,encoding='utf8')
(B/'documentation/LIRE_MOI.txt').write_text('''INTERCOMM - KIT D’IDENTITÉ GRAPHIQUE
Nom : InterComm. Signature : Les territoires en lien.
Commencer par Identite_InterComm.html ou documentation/InterComm_Charte_graphique.pdf.
svg/ : logos vectoriels, symbole, version blanche, monochrome, verticale, icône et motif.
png/ : exports sur fond transparent pour les documents courants.
icones/ : huit pictogrammes SVG cohérents.
integration/ : palette, règles et variables CSS réutilisables.
InterComm_Planche_identite.png : aperçu global.
Le logo utilise des tracés et ne dépend d’aucune police installée.
L’interface conserve Segoe UI avec repli Arial / sans-serif. Aucune police n’est distribuée.
Les variantes blanches sont prévues pour les fonds foncés et peuvent sembler invisibles sur fond blanc.
Les fichiers sont réutilisables et modifiables par l’équipe pour InterComm.
''',encoding='utf8')
print('BRAND_GUIDE_READY')
