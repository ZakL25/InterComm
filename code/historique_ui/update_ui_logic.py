"""Archive de transformation ponctuelle ; ne pas lancer sur la version actuelle."""
import os
if os.environ.get('INTERCOMM_EXECUTER_ARCHIVE_UI') != '1':
    raise SystemExit('Archive historique : dépend d’une ancienne interface. Lire docs/HISTORIQUE_DU_PROJET.md avant toute utilisation.')
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];p=ROOT/'outputs/InterComm_Final/site/dist/app.js';s=p.read_text(encoding='utf8')
def rep(a,b):
    global s
    assert a in s,a[:100];s=s.replace(a,b)
start=s.index('function tab(');end=s.index('document.querySelectorAll',start)
# Replace the whole original tab function, up to its following binding statement.
end=s.index("document.querySelectorAll('[data-tab]').forEach(b=>b.onclick",start)
s=s[:start]+'''const viewNames={diagnostic:'Accès aux services',simulation:'Coopération communale',qualite:'Sources & méthode'};
function tab(t){if(!viewNames[t])t='diagnostic';document.querySelectorAll('.view').forEach(v=>v.hidden=v.id!==t);document.querySelectorAll('[data-tab]').forEach(b=>{const active=b.dataset.tab===t;b.classList.toggle('active',active);b.setAttribute('aria-selected',String(active));b.tabIndex=active?0:-1;});$('viewName').textContent=viewNames[t];history.replaceState(null,'','#'+t);}
'''+s[end:]
rep("const centers=new Map(D.communes.map(c=>[c.code,center(c.code)]));", "const centers=new Map(D.communes.map(c=>[c.code,center(c.code)]));\nconst mapPaths=new Map(D.geojson.features.map(f=>[f.properties.code,path(f.geometry)]));\nconst normalizeSearch=s=>String(s).normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLocaleLowerCase('fr').trim();\nconst scrollBehavior=()=>matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth';")
rep("return'#e2e7eb'", "return'#e6e4df'")
rep('[[208,239,223],[8,123,120],[19,53,76]]','[[220,235,249],[87,146,208],[24,75,134]]')
start=s.index('function selectCommune(');end=s.index('function renderDiagnostic(',start)
s=s[:start]+'''function selectCommune(code){selected=code;renderDetail();document.querySelectorAll('#map path').forEach(el=>{const active=el.dataset.code===code;el.classList.toggle('selected',active);el.setAttribute('aria-pressed',String(active))});document.querySelectorAll('#ranking button').forEach(b=>{const active=b.dataset.code===code;b.setAttribute('aria-pressed',String(active));b.closest('tr').classList.toggle('selected',active)})}
function renderDetail(){const c=byCode.get(selected);if(!c){$('detail').innerHTML='<span class="tag">FICHE COMMUNALE</span><div class="detail-empty"><svg viewBox="0 0 48 48" aria-hidden="true"><path d="M7 10l11-3 12 3 11-3v30l-11 3-12-3-11 3zM18 7v30M30 10v30"/><circle cx="24" cy="22" r="6"/></svg><h3>Votre commune, en détail</h3><p>Cliquez sur la carte ou recherchez une commune pour consulter ses indicateurs.</p><button id="findCommune" class="outline">Rechercher une commune</button></div><p class="annotation">Les communes sans indicateur renseigné apparaissent en gris. Elles ne correspondent pas à une distance nulle.</p>';$('findCommune').onclick=()=>{$('search').scrollIntoView({behavior:scrollBehavior(),block:'center'});$('search').focus({preventScroll:true})};return;}const field=$('service').value,r=D.douars.filter(d=>d.commune_code===c.code),stat=M.diagnose(r,field,+$('threshold').value);$('detail').innerHTML='<span class="tag">'+esc(c.province)+'</span><h3 style="margin-top:12px;margin-bottom:0">'+esc(c.name)+'</h3><p class="big">'+fmt(stat.mean,1)+' <small style="font-size:18px">km</small></p><p style="margin:0">'+esc($('service').selectedOptions[0].text)+'<br><small>Moyenne pondérée par les ménages renseignés</small></p><hr><dl><dt>Population légale de la commune</dt><dd>'+fmt(c.population_legal)+'</dd><dt>Douars renseignés / total</dt><dd>'+stat.valid+' / '+stat.rows+'</dd><dt>Douars masqués</dt><dd>'+fmt(stat.missing)+'</dd><dt>Habitants de douars renseignés</dt><dd>'+fmt(stat.covered)+'</dd><dt>Habitants de douars au-delà de '+$('threshold').value+' km</dt><dd>'+fmt(stat.above)+'</dd></dl><p class="annotation">Les effectifs concernent les douars du fichier rural. Code HCP : '+esc(c.code)+'.</p><button id="clearCommune" class="quiet">Effacer la sélection</button>';$('clearCommune').onclick=()=>selectCommune(null);}
'''+s[end:]
rep("const term=$('search').value.toLocaleLowerCase('fr');", "const term=normalizeSearch($('search').value);")
rep("(c.name+' '+c.name_ar).toLocaleLowerCase('fr').includes(term)","normalizeSearch(c.name+' '+c.name_ar).includes(term)")
rep(".sort((a,b)=>(b.s.mean??-1)-(a.s.mean??-1))", ".sort((a,b)=>$('sort').value==='name'?a.c.name.localeCompare(b.c.name,'fr'):$('sort').value==='population'?b.s.above-a.s.above:(b.s.mean??-1)-(a.s.mean??-1))")
rep("+path(f.geometry)+", "+mapPaths.get(f.properties.code)+")
rep("$('detail').scrollIntoView({behavior:'smooth',block:'nearest'})", "$('detail').scrollIntoView({behavior:scrollBehavior(),block:'nearest'})")
rep("renderDetail();if(selected)selectCommune(selected);}", "if(selected&&p&&byCode.get(selected).province!==p)selected=null;renderDetail();if(selected)selectCommune(selected);$('resultCount').textContent=ranked.length+' commune'+(ranked.length>1?'s':'')+' affichée'+(ranked.length>1?'s':'');$('legendMax').textContent=fmt(max,1)+' km et plus';renderInsight(s,field,threshold,p);bindMapTooltip();}")
rep('fill="#eaf0f2"','fill="#eaf0f7"')
rep('stroke="#087b79"','stroke="#2267b5"')
rep('fill="#087b79"','fill="#2267b5"')
rep("['service','province','threshold'].forEach", "['service','province','threshold','sort'].forEach")
# Functions remain separate from numerical calculations in model.js.
s+='''
function renderInsight(stat,field,threshold,province){const subject={distance_centre_sante_hopital_km:'à un centre de santé ou un hôpital',distance_ecole_primaire_km:'à une école primaire',distance_college_km:'à un collège',distance_lycee_km:'à un lycée',distance_route_goudronnee_km:'à une route goudronnée',distance_route_carrossable_km:'à une route carrossable'}[field];if(!stat.valid){$('insightText').textContent='Aucun indicateur renseigné pour cette sélection. Essayez un autre périmètre.';return;}$('insightText').innerHTML='Dans '+esc(province||'la région')+', <b>'+fmt(stat.above)+' habitants</b> vivent dans des douars dont la distance moyenne '+subject+' dépasse <b>'+threshold+' km</b>. Cette lecture porte sur <b>'+fmt(stat.valid)+' douars renseignés</b>.';}
function bindMapTooltip(){const tip=$('mapTooltip'),area=tip.parentElement;document.querySelectorAll('#map path').forEach(el=>{const c=byCode.get(el.dataset.code),disabled=!!$('province').value&&c.province!==$('province').value;el.setAttribute('aria-disabled',String(disabled));if(disabled)el.tabIndex=-1;el.onpointermove=e=>{if(disabled)return;tip.textContent=c.name+' · '+fmt(c.distance_stats[$('service').value].mean_km,1)+' km';tip.hidden=false;const box=area.getBoundingClientRect();tip.style.left=Math.max(5,Math.min(box.width-tip.offsetWidth-5,e.clientX-box.left+12))+'px';tip.style.top=Math.max(0,e.clientY-box.top-tip.offsetHeight-12)+'px';};el.onpointerleave=()=>{tip.hidden=true};el.onblur=()=>{tip.hidden=true};});}
$('resetFilters').onclick=()=>{$('service').value='distance_centre_sante_hopital_km';$('province').value='';$('threshold').value='10';$('search').value='';$('sort').value='distance';selected=null;renderDiagnostic();};
$('resetScenario').onclick=()=>{$('closed').value='';$('speed').value='1';$('minutes').value='60';renderRoutes();};
const navButtons=[...document.querySelectorAll('[role=tab]')];navButtons.forEach((b,i)=>b.addEventListener('keydown',e=>{let j;if(e.key==='ArrowRight'||e.key==='ArrowDown')j=(i+1)%navButtons.length;else if(e.key==='ArrowLeft'||e.key==='ArrowUp')j=(i+navButtons.length-1)%navButtons.length;else if(e.key==='Home')j=0;else if(e.key==='End')j=navButtons.length-1;else return;e.preventDefault();tab(navButtons[j].dataset.tab);navButtons[j].focus();}));
'''
# Initial render calls above may use hoisted functions; all referenced DOM elements already exist.
p.write_text(s,encoding='utf8');print('UI_LOGIC_UPDATED')
